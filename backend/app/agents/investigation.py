from typing import NotRequired, TypedDict

from langgraph.graph import END, START, StateGraph

from backend.app.rag.retrieval import AlertKind, retrieve

PLAYBOOKS = {
    "failed_logins": (
        "medium",
        "Échecs d’authentification signalés. Confirmer leur fréquence et vérifier si une connexion a réussi ensuite.",
        "Journaliser une simulation de vérification du compte.",
        "SOC-AUTH-01",
    ),
    "endpoint_detection": (
        "high",
        "Détection signalée par la protection du poste. Examiner le verdict et les événements associés avant toute intervention.",
        "Journaliser une simulation de mise en quarantaine.",
        "SOC-ENDPOINT-01",
    ),
    "policy_violation": (
        "low",
        "Écart de politique signalé. Vérifier la règle et les exceptions autorisées avec le propriétaire du poste.",
        "Journaliser une simulation de notification.",
        "SOC-POLICY-01",
    ),
}


class Investigation(TypedDict):
    kind: AlertKind
    stages: list[str]
    query: NotRequired[str]
    evidence: NotRequired[list[dict]]


def triage(state: Investigation):
    return {"query": PLAYBOOKS[state["kind"]][1], "stages": ["triage"]}


def retrieve_guides(state: Investigation):
    evidence = retrieve(state["query"], state["kind"], limit=2)
    return {
        "evidence": [document.model_dump() for document in evidence],
        "stages": [*state["stages"], "retrieval"],
    }


def review(state: Investigation):
    return {"stages": [*state["stages"], "human_review_required"]}


builder = StateGraph(Investigation)
builder.add_node("triage", triage)
builder.add_node("retrieval", retrieve_guides)
builder.add_node("review", review)
builder.add_edge(START, "triage")
builder.add_edge("triage", "retrieval")
builder.add_edge("retrieval", "review")
builder.add_edge("review", END)
workflow = builder.compile()


def investigate(kind: AlertKind):
    return workflow.invoke({"kind": kind, "stages": []})
