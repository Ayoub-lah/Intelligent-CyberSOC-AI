"""Compare direct retrieval with the LangGraph investigation workflow."""
import json
from statistics import median
from time import perf_counter

from backend.app.agents.investigation import PLAYBOOKS, investigate
from backend.app.core.config import BASE_DIR
from backend.app.rag.retrieval import index, retrieve
from llmops.provenance import provenance


def direct(kind):
    reference_query = PLAYBOOKS[kind][1]
    return retrieve(reference_query, kind, limit=2)


def main():
    dataset = "data/evaluation/retrieval.json"
    cases = json.loads((BASE_DIR / dataset).read_text(encoding="utf-8"))
    index()
    investigate(cases[0]["kind"])
    direct_times, workflow_times = [], []
    exact_matches = 0
    for case in cases:
        start = perf_counter()
        standalone = direct(case["kind"])
        direct_times.append((perf_counter() - start) * 1000)
        start = perf_counter()
        workflow = investigate(case["kind"])
        workflow_times.append((perf_counter() - start) * 1000)
        exact_matches += [item.id for item in standalone] == [
            item["id"] for item in workflow["evidence"]
        ]
    print(json.dumps({
        "provenance": provenance(dataset, "backend/app/agents/investigation.py"),
        "cases": len(cases),
        "exact_evidence_matches": exact_matches,
        "median_direct_ms": round(median(direct_times), 3),
        "median_workflow_ms": round(median(workflow_times), 3),
    }, indent=2))


if __name__ == "__main__":
    main()
