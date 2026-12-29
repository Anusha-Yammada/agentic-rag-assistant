import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:  # the context manager runs startup, which loads the sample docs
        yield c


def test_health(client):
    body = client.get("/api/v1/health").json()
    assert body["status"] == "healthy" and body["llm_provider"] == "offline"


def test_chat_returns_answer_sources_and_trace(client):
    response = client.post("/api/v1/chat", json={"query": "How long does a refill request take?", "session_id": "api"})
    assert response.status_code == 200
    body = response.json()
    assert "2 business days" in body["final_answer"]
    assert body["sources"][0]["metadata"]["filename"] == "medication_refills.md"
    assert body["model"] == "offline-rules"


def test_empty_query_is_rejected(client):
    assert client.post("/api/v1/chat", json={"query": "  ", "session_id": "api"}).status_code == 400


def test_document_lifecycle(client):
    added = client.post("/api/v1/documents/text", json={"filename": "parking.txt", "content": "Visitor parking is free in Lot B."}).json()
    answer = client.post("/api/v1/chat", json={"query": "Where is visitor parking?", "session_id": "api"}).json()
    assert "Lot B" in answer["final_answer"]
    assert client.delete(f"/api/v1/documents/{added['document_id']}").status_code == 200
    assert client.delete(f"/api/v1/documents/{added['document_id']}").status_code == 404


def test_file_upload(client):
    ok = client.post("/api/v1/documents/upload", files={"file": ("note.md", b"# Note\nHello", "text/markdown")})
    assert ok.status_code == 200
    client.delete(f"/api/v1/documents/{ok.json()['document_id']}")
    assert client.post("/api/v1/documents/upload", files={"file": ("a.pdf", b"%PDF\xff\xfe", "application/pdf")}).status_code == 415


def test_metrics(client):
    assert client.get("/api/v1/evaluation/metrics").json()["total_queries"] > 0
