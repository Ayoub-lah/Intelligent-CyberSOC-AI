import sqlite3
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal
from uuid import uuid4

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, ConfigDict, Field

from backend.app.core.config import BASE_DIR
from backend.app.agents.investigation import PLAYBOOKS, investigate
from backend.app.rag.retrieval import AlertKind

router = APIRouter(prefix="/incidents", tags=["Incidents"])

class Alert(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    kind: AlertKind
    host: str = Field(min_length=1, max_length=63, pattern=r"^[a-zA-Z0-9][a-zA-Z0-9.-]*$")


class Decision(BaseModel):
    model_config = ConfigDict(extra="forbid")

    decision: Literal["approve", "reject"]


def database(request: Request) -> sqlite3.Connection:
    path = getattr(request.app.state, "soc_db", BASE_DIR / "data" / "incidents.sqlite3")
    connection = sqlite3.connect(Path(path), timeout=10)
    connection.row_factory = sqlite3.Row
    connection.executescript("""
        CREATE TABLE IF NOT EXISTS incidents (
            id TEXT PRIMARY KEY, kind TEXT NOT NULL, host TEXT NOT NULL,
            status TEXT NOT NULL, created_at TEXT NOT NULL
        );
        CREATE INDEX IF NOT EXISTS incidents_host ON incidents(host);
        CREATE TABLE IF NOT EXISTS audit (
            sequence INTEGER PRIMARY KEY, incident_id TEXT NOT NULL,
            event TEXT NOT NULL, timestamp TEXT NOT NULL
        );
    """)
    return connection


def timestamp() -> str:
    return datetime.now(timezone.utc).isoformat()


def audit(connection: sqlite3.Connection, incident_id: str, event: str) -> None:
    connection.execute(
        "INSERT INTO audit (incident_id, event, timestamp) VALUES (?, ?, ?)",
        (incident_id, event, timestamp()),
    )


def summarize(row: sqlite3.Row) -> dict:
    risk, explanation, action, source = PLAYBOOKS[row["kind"]]
    return dict(row) | {
        "risk": risk,
        "explanation": explanation,
        "action": action,
        "source": source,
    }


def detail(connection: sqlite3.Connection, incident_id: str) -> dict:
    row = connection.execute(
        "SELECT * FROM incidents WHERE id = ?", (incident_id,)
    ).fetchone()
    if row is None:
        raise HTTPException(404, "Incident introuvable.")
    related = connection.execute(
        "SELECT id, kind FROM incidents WHERE host = ? AND id <> ? "
        "ORDER BY created_at DESC LIMIT 10",
        (row["host"], incident_id),
    )
    events = connection.execute(
        "SELECT event, timestamp FROM audit WHERE incident_id = ? ORDER BY sequence",
        (incident_id,),
    )
    investigation = investigate(row["kind"])
    return summarize(row) | {
        "related": [dict(item) for item in related],
        "evidence": investigation["evidence"],
        "stages": investigation["stages"],
        "audit": [dict(item) for item in events],
    }


@router.get("")
def list_incidents(request: Request):
    with closing(database(request)) as connection:
        rows = connection.execute("SELECT * FROM incidents ORDER BY created_at DESC LIMIT 100")
        return [summarize(row) for row in rows]


@router.post("", status_code=201)
def create_incident(alert: Alert, request: Request):
    incident_id = str(uuid4())
    with closing(database(request)) as connection:
        with connection:
            connection.execute(
                "INSERT INTO incidents VALUES (?, ?, ?, 'pending', ?)",
                (incident_id, alert.kind, alert.host.lower(), timestamp()),
            )
            audit(connection, incident_id, "alert_received")
            audit(connection, incident_id, "recommendation_created")
        return detail(connection, incident_id)


@router.get("/{incident_id}")
def get_incident(incident_id: str, request: Request):
    with closing(database(request)) as connection:
        return detail(connection, incident_id)


@router.post("/{incident_id}/decision")
def decide(incident_id: str, decision: Decision, request: Request):
    approved = decision.decision == "approve"
    status = "simulated" if approved else "rejected"
    with closing(database(request)) as connection:
        with connection:
            updated = connection.execute(
                "UPDATE incidents SET status = ? WHERE id = ? AND status = 'pending'",
                (status, incident_id),
            )
            if updated.rowcount == 0:
                detail(connection, incident_id)
                raise HTTPException(409, "Une décision a déjà été enregistrée.")
            audit(connection, incident_id, "approved" if approved else "rejected")
            if approved:
                audit(connection, incident_id, "simulation_recorded")
        return detail(connection, incident_id)
