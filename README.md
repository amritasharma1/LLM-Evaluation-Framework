# LLM Evaluation Framework

A portfolio-ready, model-agnostic evaluation workbench for measuring LLM response quality, grounding, latency, token usage, and estimated inference cost.

## Why this project?
A response that sounds convincing is not necessarily correct. This framework turns evaluation into a repeatable product workflow: define test cases, run a model adapter, score outputs, inspect failures, and compare results over time.

## Evaluation dimensions

| Dimension | What it measures | Method in this starter |
|---|---|---|
| Answer relevance | Whether the response addresses the question | Lightweight lexical overlap heuristic |
| Grounding / faithfulness proxy | Whether answer terms are supported by supplied context | Context-term coverage heuristic |
| Unsupported-term flag | Terms in the answer not found in context or question | Heuristic review flag; not proof of hallucination |
| Exact match | Whether output matches an expected answer | Normalized exact comparison |
| Latency | End-to-end model call duration | Wall-clock timing |
| Token usage | Approximate prompt and completion tokens | Word-based estimate; replace with provider tokenizer for production |
| Estimated cost | Approximate input + output cost | Configurable per-million token rates |

**Important:** lexical scores are diagnostic baselines, not semantic truth measurements. A production evaluator should add human review and/or calibrated model-based judges, domain-specific assertions, and provider tokenizers.

## Quick start

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python -m eval_framework.cli --dataset data/evaluation_cases.jsonl --output reports/latest.json
streamlit run dashboard/app.py
```

The default demo adapter is deterministic and requires no API key. It makes the workflow runnable immediately. Replace it with a provider adapter in `eval_framework/adapters.py` when connecting a real LLM.

## Project structure

```text
llm-evaluation-framework/
├── eval_framework/
│   ├── adapters.py
│   ├── metrics.py
│   ├── runner.py
│   └── cli.py
├── dashboard/app.py
├── data/evaluation_cases.jsonl
├── reports/.gitkeep
├── tests/
├── config/costs.json
├── requirements.txt
└── pyproject.toml
```

## Add your own test cases

Each line in `data/evaluation_cases.jsonl` is one JSON object:

```json
{
  "id": "billing-001",
  "category": "factual_qa",
  "question": "What is the invoice due date?",
  "context": "The invoice is due within 30 calendar days of issue.",
  "expected_answer": "Within 30 calendar days of issue."
}
```

## Connect a real model

Implement the `generate(prompt, context)` method in `eval_framework/adapters.py`. Return a dictionary with `answer` and optionally `input_tokens` and `output_tokens`. Keep secrets in environment variables; never commit API keys.

## Product interpretation

Use score trends to identify regressions, not as a single release gate. Define acceptance thresholds by use case, review flagged examples, and retain the dataset/version used for each evaluation run.

## Roadmap

- Provider-specific tokenizers and pricing
- LLM-as-a-judge with calibrated rubrics
- Embedding-based semantic similarity
- Retrieval precision/recall for RAG pipelines
- Run history and model/version comparison
- Human review workflow and exportable scorecards
