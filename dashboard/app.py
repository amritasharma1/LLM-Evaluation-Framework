import json
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import pandas as pd
import streamlit as st
from eval_framework.adapters import DemoAdapter
from eval_framework.runner import load_dataset, run_evaluation

st.set_page_config(page_title="LLM Evaluation Workbench", layout="wide")
st.title("LLM Evaluation Workbench")
st.caption("A repeatable quality, grounding, latency, and cost evaluation workflow.")

dataset_path = Path("data/evaluation_cases.jsonl")
pricing_path = Path("config/costs.json")
if not dataset_path.exists():
    st.error("Dataset not found. Run this app from the project root.")
    st.stop()

cases = load_dataset(str(dataset_path))
pricing = json.loads(pricing_path.read_text(encoding="utf-8"))
if st.button("Run evaluation", type="primary"):
    report = run_evaluation(cases, DemoAdapter(), pricing)
    st.session_state["report"] = report

report = st.session_state.get("report")
if report:
    s = report["summary"]
    a,b,c,d = st.columns(4)
    a.metric("Test cases", s["total_cases"])
    b.metric("Avg. grounding proxy", f'{s["avg_grounding_proxy"]:.0%}')
    c.metric("Avg. latency", f'{s["avg_latency_ms"]:.1f} ms')
    d.metric("Estimated cost", f'${s["total_estimated_cost_usd"]:.6f}')
    st.subheader("Evaluation results")
    df = pd.DataFrame(report["results"])
    st.dataframe(df[["id","category","relevance_proxy","grounding_proxy","latency_ms",
                     "input_tokens","output_tokens","estimated_cost_usd","unsupported_terms"]],
                 use_container_width=True)
    st.subheader("Inspect a test case")
    selected = st.selectbox("Case", df["id"].tolist())
    row = next(r for r in report["results"] if r["id"] == selected)
    st.write("**Question**", row["question"])
    st.write("**Context**", row["context"])
    st.write("**Expected answer**", row["expected_answer"])
    st.write("**Model answer**", row["answer"])
    st.write("**Unsupported-term review flags**", row["unsupported_terms"] or "None")
    st.info("These lexical metrics are screening signals. They do not establish factual correctness.")
    st.download_button("Download report JSON", json.dumps(report, indent=2),
                       file_name="llm-evaluation-report.json", mime="application/json")
else:
    st.info("Click **Run evaluation** to score the included sample dataset.")
    st.write("Included test cases:", len(cases))
