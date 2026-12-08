from types import SimpleNamespace

import pytest

from backend.app.agents.investigation import investigate
from backend.app.llm.triage import assess
from backend.app.rag.retrieval import retrieve


def test_investigation_returns_guides_and_requires_review():
    result = investigate("failed_logins")
    assert result["stages"] == ["triage", "retrieval", "human_review_required"]
    assert result["evidence"][0]["id"] == "SOC-AUTH-01"
    assert retrieve("refus de connexion", "failed_logins", "none") == []


@pytest.mark.parametrize("citation", ["SOC-AUTH-01", "unavailable"])
def test_model_adapter_checks_citations(citation):
    def chat(**kwargs):
        assert "tools" not in kwargs
        assert kwargs["format"]["additionalProperties"] is False
        return SimpleNamespace(
            message=SimpleNamespace(content=(
                '{"kind":"failed_logins","risk":"medium",'
                '"explanation":"Refus répétés.","citations":["' + citation + '"]}'
            )),
            eval_duration=1_000_000_000,
            eval_count=12,
        )

    client = SimpleNamespace(chat=chat)
    evidence = retrieve("refus de connexion", "failed_logins", "graph")
    if citation == "unavailable":
        with pytest.raises(ValueError, match="unavailable reference"):
            assess(client, "test-model", "refus de connexion", evidence)
    else:
        output, metrics = assess(client, "test-model", "refus de connexion", evidence)
        assert output.citations == [citation]
        assert metrics["tokens_per_second"] == 12
