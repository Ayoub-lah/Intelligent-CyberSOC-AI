import pytest
from fastapi.testclient import TestClient

from backend.app.main import app


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(app.state, "soc_db", tmp_path / "incidents.sqlite3", raising=False)
    return TestClient(app)


def test_approval_is_recorded_once_and_related_alerts_share_a_host(client):
    endpoint = "/api/v1/incidents"
    first = client.post(endpoint, json={"kind": "failed_logins", "host": "Poste-01"})
    assert first.status_code == 201
    incident = first.json()
    assert incident["status"] == "pending"
    assert incident["host"] == "poste-01"
    second = client.post(endpoint, json={"kind": "endpoint_detection", "host": "poste-01"})
    assert second.json()["related"] == [{"id": incident["id"], "kind": "failed_logins"}]

    url = f"{endpoint}/{incident['id']}"
    assert client.post(f"{url}/decision", json={"decision": "approve"}).status_code == 200
    assert client.post(f"{url}/decision", json={"decision": "approve"}).status_code == 409
    detail = client.get(url).json()
    assert detail["status"] == "simulated"
    assert [entry["event"] for entry in detail["audit"]] == [
        "alert_received", "recommendation_created", "approved", "simulation_recorded",
    ]


def test_rejection_and_invalid_payloads_do_not_record_simulation(client):
    endpoint = "/api/v1/incidents"
    assert client.post(endpoint, json={"kind": "unknown", "host": "poste"}).status_code == 422
    incident = client.post(endpoint, json={"kind": "policy_violation", "host": "poste"}).json()
    url = f"{endpoint}/{incident['id']}/decision"
    assert client.post(url, json={"decision": "approve", "command": "invalid"}).status_code == 422
    rejected = client.post(url, json={"decision": "reject"}).json()
    assert rejected["status"] == "rejected"
    assert rejected["audit"][-1]["event"] == "rejected"
    assert all(entry["event"] != "simulation_recorded" for entry in rejected["audit"])
    assert client.post(f"{endpoint}/missing/decision", json={"decision": "approve"}).status_code == 404
