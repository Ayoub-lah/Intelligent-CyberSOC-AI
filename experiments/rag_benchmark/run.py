"""Compare retrieval modes on the tracked synthetic evaluation set."""
import json
from statistics import mean, median
from time import perf_counter

from backend.app.core.config import BASE_DIR
from backend.app.rag.retrieval import index, retrieve

MODES = ("none", "vector", "graph", "hybrid")
from llmops.provenance import provenance


def evaluate(cases, mode, k=2):
    recalls = []
    reciprocal_ranks = []
    elapsed = []
    for case in cases:
        start = perf_counter()
        matches = retrieve(case["query"], case["kind"], mode, k)
        elapsed.append((perf_counter() - start) * 1000)
        relevant = set(case["relevant"])
        ranks = [rank for rank, match in enumerate(matches, 1) if match.id in relevant]
        recalls.append(len(ranks) / len(relevant))
        reciprocal_ranks.append(1 / ranks[0] if ranks else 0)
    return {
        "recall_at_k": round(mean(recalls), 4),
        "mrr_at_k": round(mean(reciprocal_ranks), 4),
        "median_latency_ms": round(median(elapsed), 3),
    }


def main():
    cases = json.loads((BASE_DIR / "data/evaluation/retrieval.json").read_text(encoding="utf-8"))
    index()
    print(json.dumps({
        "provenance": provenance("data/evaluation/retrieval.json", 'backend/app/rag/retrieval.py', 'data/knowledge_base/playbooks.json'),
        "cases": len(cases),
        "k": 2,
        "results": {mode: evaluate(cases, mode) for mode in MODES},
    }, indent=2))


if __name__ == "__main__":
    main()
