"""Evaluation orchestration and report generation."""
import json
import time
from pathlib import Path
from .metrics import overlap_score, context_coverage, unsupported_terms, exact_match

def estimate_tokens(text: str) -> int:
    # Rough, provider-neutral estimate. Replace with the provider's tokenizer in production.
    return max(1, round(len((text or "").split()) * 1.3)) if (text or "").strip() else 0

def load_dataset(path: str) -> list[dict]:
    rows = []
    with open(path, encoding="utf-8") as f:
        for line_no, line in enumerate(f, 1):
            if line.strip():
                try:
                    rows.append(json.loads(line))
                except json.JSONDecodeError as exc:
                    raise ValueError(f"Invalid JSON on line {line_no}: {exc}") from exc
    return rows

def evaluate_case(case: dict, adapter, pricing: dict) -> dict:
    question, context = case["question"], case.get("context", "")
    prompt = f"Question: {question}\nContext: {context}"
    started = time.perf_counter()
    result = adapter.generate(question, context)
    latency_ms = round((time.perf_counter() - started) * 1000, 2)
    answer = str(result.get("answer", ""))
    input_tokens = result.get("input_tokens")
    output_tokens = result.get("output_tokens")
    input_tokens = int(input_tokens) if input_tokens is not None else estimate_tokens(prompt)
    output_tokens = int(output_tokens) if output_tokens is not None else estimate_tokens(answer)
    in_rate = float(pricing.get("input_cost_per_1m_tokens", 0))
    out_rate = float(pricing.get("output_cost_per_1m_tokens", 0))
    cost = (input_tokens * in_rate + output_tokens * out_rate) / 1_000_000
    expected = case.get("expected_answer", "")
    return {
        "id": case.get("id", "unknown"),
        "category": case.get("category", "uncategorized"),
        "question": question,
        "context": context,
        "expected_answer": expected,
        "answer": answer,
        "relevance_proxy": overlap_score(answer, question + " " + expected),
        "grounding_proxy": context_coverage(answer, context),
        "unsupported_terms": unsupported_terms(answer, context, question),
        "exact_match": exact_match(answer, expected) if expected else None,
        "latency_ms": latency_ms,
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "estimated_cost_usd": round(cost, 8),
    }

def run_evaluation(dataset: list[dict], adapter, pricing: dict) -> dict:
    results = [evaluate_case(case, adapter, pricing) for case in dataset]
    count = len(results)
    numeric = lambda key: round(sum(r[key] for r in results) / count, 4) if count else 0
    exact_rows = [r["exact_match"] for r in results if r["exact_match"] is not None]
    summary = {
        "total_cases": count,
        "avg_relevance_proxy": numeric("relevance_proxy"),
        "avg_grounding_proxy": numeric("grounding_proxy"),
        "avg_latency_ms": numeric("latency_ms"),
        "total_input_tokens": sum(r["input_tokens"] for r in results),
        "total_output_tokens": sum(r["output_tokens"] for r in results),
        "total_estimated_cost_usd": round(sum(r["estimated_cost_usd"] for r in results), 8),
        "exact_match_rate": round(sum(exact_rows) / len(exact_rows), 4) if exact_rows else None,
        "cases_with_unsupported_terms": sum(bool(r["unsupported_terms"]) for r in results),
    }
    return {"summary": summary, "results": results}

def save_report(report: dict, output_path: str) -> None:
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(report, indent=2), encoding="utf-8")
