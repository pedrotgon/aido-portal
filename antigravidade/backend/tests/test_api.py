import os

from fastapi.testclient import TestClient

from app.server import app


client = TestClient(app)


def test_health_and_model_config():
    health = client.get("/health")
    assert health.status_code == 200
    assert health.json()["status"] == "ok"
    assert health.json()["adk"] == "ready"

    config = client.get("/system/config")
    assert config.status_code == 200
    assert config.json()["default_model"] == "gemini-3.5-flash"


def test_upload_uses_safe_server_path():
    response = client.post(
        "/upload",
        files={"file": ("audio teste.mp3", b"audio", "audio/mpeg")},
        data={"doc_id": "doc/123"},
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["filename"] == "audio teste.mp3"
    assert os.path.exists(payload["file_token"])
    assert os.path.dirname(payload["file_token"]).endswith("data/entrada")
