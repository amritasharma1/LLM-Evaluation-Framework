"""Run an evaluation from the command line."""
import argparse
import json
from .adapters import DemoAdapter
from .runner import load_dataset, run_evaluation, save_report

def main():
    parser = argparse.ArgumentParser(description="Evaluate an LLM application on a JSONL dataset.")
    parser.add_argument("--dataset", default="data/evaluation_cases.jsonl")
    parser.add_argument("--output", default="reports/latest.json")
    parser.add_argument("--pricing", default="config/costs.json")
    args = parser.parse_args()
    dataset = load_dataset(args.dataset)
    pricing = json.loads(open(args.pricing, encoding="utf-8").read())
    report = run_evaluation(dataset, DemoAdapter(), pricing)
    save_report(report, args.output)
    print(json.dumps(report["summary"], indent=2))
    print(f"\nDetailed report saved to: {args.output}")

if __name__ == "__main__":
    main()
