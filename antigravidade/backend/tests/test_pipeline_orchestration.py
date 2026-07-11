from unittest.mock import AsyncMock, patch

import pytest
from fastapi.testclient import TestClient

from app.server import app


client = TestClient(app)
DOC_ID = "test-doc-123"
AGENT_OUTPUTS = [
    "Estrutura fiel.",
    "Revisão fiel.",
    "# Manual\n\n## 1. PROCEDIMENTO\n\nConteúdo.",
    "# Manual\n\n## 1. PROCEDIMENTO\n\nConteúdo.",
]


@pytest.fixture
def mock_agents():
    with patch("app.server.run_adhoc_agent", new_callable=AsyncMock) as agent:
        agent.side_effect = AGENT_OUTPUTS.copy()
        yield agent


def _stream(payload):
    with client.stream("POST", "/pipeline/run", json=payload) as response:
        assert response.status_code == 200
        return "".join(line for line in response.iter_lines() if line)


def test_pipeline_run_text_flow(mock_agents):
    output = _stream({
        "doc_id": DOC_ID,
        "title": "Manual de Teste",
        "text_content": "Texto original.",
        "instructions": "Preserve o conteúdo.",
    })
    assert "Usando texto fornecido" in output
    assert "Auditando fidelidade factual" in output
    assert "event: complete" in output
    assert "manual_docx_path" in output
    assert mock_agents.await_count == 4


def test_pipeline_run_instructions_only_flow(mock_agents):
    output = _stream({"doc_id": DOC_ID, "instructions": "Crie um manual curto."})
    assert "Usando instruções como conteúdo base" in output
    assert "event: complete" in output


def test_pipeline_error_when_input_is_missing(mock_agents):
    output = _stream({"doc_id": DOC_ID})
    assert "event: error" in output
    assert "Nenhum conte" in output
    mock_agents.assert_not_awaited()


def test_pipeline_transcription_error(mock_agents):
    with patch(
        "app.create.subagents.transcription.tools.transcribe_video.transcribe_video",
        new_callable=AsyncMock,
        return_value="Error: File not found",
    ):
        output = _stream({"doc_id": DOC_ID, "file_token": "invalid.mp3"})
    assert "event: error" in output
    assert "File not found" in output
    mock_agents.assert_not_awaited()
