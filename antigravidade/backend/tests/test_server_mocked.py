from fastapi.testclient import TestClient

from app.server import app


client = TestClient(app)


def test_health_check_shape():
    response = client.get("/health")
    assert response.status_code == 200
    payload = response.json()
    assert payload["agent"] == "Aido Orchestrator"
    assert payload["whisper"] == "ready"
    assert payload["postgres"] == "inactive"


def test_cors_headers_for_local_frontend():
    response = client.options(
        "/pipeline/run",
        headers={
            "Origin": "http://localhost:3000",
            "Access-Control-Request-Method": "POST",
        },
    )
    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == "http://localhost:3000"


def test_removed_chat_endpoint_is_not_advertised():
    response = client.post("/chat", json={"message": "Hello", "history": []})
    assert response.status_code == 404
