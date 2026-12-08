"""Import the curated playbook graph into a development Neo4j database."""
import os

from neo4j import GraphDatabase

from backend.app.rag.retrieval import index


def sync(driver, database: str):
    documents, _, _ = index()
    records, _, _ = driver.execute_query(
        """
        UNWIND $documents AS document
        MERGE (playbook:SocPlaybook {id: document.id})
        SET playbook.title = document.title, playbook.body = document.body
        MERGE (kind:SocAlertKind {name: document.kind})
        MERGE (kind)-[:HAS_PLAYBOOK]->(playbook)
        RETURN count(playbook) AS imported
        """,
        documents=[document.model_dump() for document in documents],
        database_=database,
    )
    return records[0]["imported"]


def main():
    with GraphDatabase.driver(
        os.getenv("NEO4J_URI", "bolt://127.0.0.1:7687"),
        auth=(os.getenv("NEO4J_USER", "neo4j"), os.environ["NEO4J_PASSWORD"]),
    ) as driver:
        print(f"Playbooks imported: {sync(driver, os.getenv('NEO4J_DATABASE', 'neo4j'))}")


if __name__ == "__main__":
    main()
