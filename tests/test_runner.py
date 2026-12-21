from eval_framework.runner import evaluate_case, run_evaluation

class StubAdapter:
    def generate(self, question, context):
        return {"answer": context}

def test_evaluate_case_records_operational_metrics():
    case = {"id":"x","question":"What is due?","context":"Due in 30 days","expected_answer":"Due in 30 days"}
    result = evaluate_case(case, StubAdapter(), {"input_cost_per_1m_tokens":1,"output_cost_per_1m_tokens":1})
    assert result["id"] == "x"
    assert result["latency_ms"] >= 0
    assert result["input_tokens"] > 0

def test_run_summary_counts_cases():
    cases = [{"id":"x","question":"Q","context":"A","expected_answer":"A"}]
    report = run_evaluation(cases, StubAdapter(), {})
    assert report["summary"]["total_cases"] == 1
