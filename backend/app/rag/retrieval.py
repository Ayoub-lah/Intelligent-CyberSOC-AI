import json
from functools import lru_cache
from typing import Literal

from pydantic import BaseModel, ConfigDict, TypeAdapter
from sklearn.feature_extraction.text import TfidfVectorizer

from backend.app.core.config import BASE_DIR

AlertKind = Literal["failed_logins", "endpoint_detection", "policy_violation"]
Mode = Literal["none", "vector", "graph", "hybrid"]


class Playbook(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)
    id: str
    kind: AlertKind
    title: str
    body: str


@lru_cache(maxsize=1)
def index():
    path = BASE_DIR / "data" / "knowledge_base" / "playbooks.json"
    documents = TypeAdapter(list[Playbook]).validate_python(
        json.loads(path.read_text(encoding="utf-8"))
    )
    if len({document.id for document in documents}) != len(documents):
        raise ValueError("Duplicate playbook ID")
    vectorizer = TfidfVectorizer(ngram_range=(1, 2))
    matrix = vectorizer.fit_transform(
        [f"{document.title} {document.body}" for document in documents]
    )
    return documents, vectorizer, matrix


def retrieve(query: str, kind: AlertKind, mode: Mode = "hybrid", limit: int = 3):
    if mode == "none":
        return []
    documents, vectorizer, matrix = index()
    similarities = (matrix @ vectorizer.transform([query]).T).toarray().ravel()
    candidates = []
    for document, similarity in zip(documents, similarities, strict=True):
        edge = document.kind == kind
        if mode == "vector":
            score = float(similarity)
        elif mode == "graph":
            score = float(edge)
        else:
            score = float(similarity) + 0.35 * edge
        if score > 0:
            candidates.append((score, document))
    candidates.sort(key=lambda item: (-item[0], item[1].id))
    return [document for _, document in candidates[:limit]]
