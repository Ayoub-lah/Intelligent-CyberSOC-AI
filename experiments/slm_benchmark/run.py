"""Evaluate installed Ollama models on synthetic alerts."""
import argparse
import json
from statistics import median

from ollama import Client
from sklearn.metrics import accuracy_score, precision_recall_fscore_support

from backend.app.core.config import BASE_DIR, settings
from backend.app.llm.triage import assess
from backend.app.rag.retrieval import retrieve
from llmops.provenance import provenance


def benchmark(client, model, cases, mode):
    expected, predicted, latencies, rates = [], [], [], []
    errors = 0
    for case in cases:
        expected.append(case["kind"])
        evidence = retrieve(case["query"], case["kind"], mode, limit=2)
        try:
            assessment, metrics = assess(client, model, case["query"], evidence)
        except ValueError:
            errors += 1
            predicted.append("invalid")
            continue
        predicted.append(assessment.kind)
        latencies.append(metrics["latency_ms"])
        if metrics["tokens_per_second"] is not None:
            rates.append(metrics["tokens_per_second"])
    precision, recall, f1, _ = precision_recall_fscore_support(
        expected, predicted, labels=sorted(set(expected)), average="macro", zero_division=0
    )
    return {
        "accuracy": accuracy_score(expected, predicted),
        "macro_precision": precision,
        "macro_recall": recall,
        "macro_f1": f1,
        "schema_or_citation_errors": errors,
        "median_valid_latency_ms": median(latencies) if latencies else None,
        "median_valid_tokens_per_second": median(rates) if rates else None,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("models", nargs="+")
    parser.add_argument(
        "--mode", choices=("none", "vector", "graph", "hybrid"), default="none"
    )
    args = parser.parse_args()
    cases = json.loads((BASE_DIR / "data/evaluation/retrieval.json").read_text(encoding="utf-8"))
    client = Client(host=settings.OLLAMA_BASE_URL, timeout=settings.LLM_TIMEOUT, trust_env=False)
    try:
        installed = {entry.model: entry.digest for entry in client.list().models}
    except (ConnectionError, OSError, RuntimeError) as error:
        parser.exit(1, f"Ollama unavailable: {error}\n")
    missing = set(args.models) - installed.keys()
    if missing:
        parser.exit(1, f"Models not installed: {', '.join(sorted(missing))}\n")
    print(json.dumps({
        "provenance": provenance("data/evaluation/retrieval.json", 'backend/app/llm/triage.py', 'data/knowledge_base/playbooks.json'),
        "cases": len(cases),
        "mode": args.mode,
        "model_digests": {model: installed[model] for model in args.models},
        "retrieval_uses_annotated_category": args.mode in {"graph", "hybrid"},
        "results": {model: benchmark(client, model, cases, args.mode) for model in args.models},
    }, indent=2))


if __name__ == "__main__":
    main()
