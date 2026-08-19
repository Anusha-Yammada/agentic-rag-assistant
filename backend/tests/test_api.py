from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health_endpoint():
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"

def test_chat_endpoint():
    response = client.post(
        "/api/v1/chat",
        json={"query": "What is our customer SLA uptime guarantee?", "session_id": "test_api_session"}
    )
    assert response.status_code == 200
    data = response.json()
    assert "final_answer" in data
    assert "sources" in data
    assert "execution_steps" in data

def test_list_documents_endpoint():
    response = client.get("/api/v1/documents")
    assert response.status_code == 200
    assert "documents" in response.json()

def test_evaluation_metrics_endpoint():
    response = client.get("/api/v1/evaluation/metrics")
    assert response.status_code == 200
    assert "total_queries" in response.json()
