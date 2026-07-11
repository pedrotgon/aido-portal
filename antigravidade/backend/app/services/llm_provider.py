"""Provider adapter for Google ADK and OpenAI-compatible local IBM endpoints."""

import os
from typing import Optional

import httpx


async def generate_ibm_text(
    *, name: str, instruction: str, content: str, model: str
) -> str:
    base_url = os.getenv("AIDO_IBM_BASE_URL", "http://127.0.0.1:11434/v1").rstrip("/")
    api_key = os.getenv("AIDO_IBM_API_KEY", "")
    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"
    payload = {
        "model": os.getenv("AIDO_IBM_MODEL", model),
        "messages": [
            {"role": "system", "content": instruction},
            {"role": "user", "content": content},
        ],
        "temperature": 0.1,
    }
    async with httpx.AsyncClient(timeout=180) as client:
        response = await client.post(f"{base_url}/chat/completions", headers=headers, json=payload)
        response.raise_for_status()
        data = response.json()
    try:
        return data["choices"][0]["message"]["content"]
    except (KeyError, IndexError, TypeError) as exc:
        raise RuntimeError(f"Resposta IBM inválida para {name}: {data}") from exc
