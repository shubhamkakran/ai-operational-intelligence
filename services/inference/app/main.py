"""Inference Service — local LLM gateway (Ollama/vLLM-compatible adapter)."""

import httpx
from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from oi_common.config import Settings, get_settings
from oi_common.fastapi_app import create_app

router = APIRouter(prefix="/api/v1")


class CompletionRequest(BaseModel):
    prompt: str
    system: str | None = None
    max_tokens: int = Field(default=1024, ge=1, le=8192)
    temperature: float = Field(default=0.2, ge=0.0, le=2.0)


class CompletionResponse(BaseModel):
    text: str
    model: str
    provider: str


@router.post("/completions", response_model=CompletionResponse)
async def completions(
    body: CompletionRequest,
    settings: Settings = Depends(get_settings),
) -> CompletionResponse:
    """Proxy to Ollama-compatible API when available."""
    ollama_url = "http://host.docker.internal:11434"
    payload = {
        "model": "llama3",
        "prompt": body.prompt,
        "system": body.system or "You are an SRE assistant. Only use provided evidence.",
        "stream": False,
        "options": {"temperature": body.temperature, "num_predict": body.max_tokens},
    }
    try:
        async with httpx.AsyncClient(timeout=120.0) as client:
            r = await client.post(f"{ollama_url}/api/generate", json=payload)
            if r.status_code == 404:
                raise httpx.HTTPError("model not found")
            r.raise_for_status()
            data = r.json()
            return CompletionResponse(
                text=data.get("response", ""),
                model=data.get("model", "unknown"),
                provider="ollama",
            )
    except httpx.HTTPError:
        return CompletionResponse(
            text=(
                "[MVP stub] Inference backend unreachable. "
                "Structured evidence reports work without LLM narrative. "
                f"Prompt length: {len(body.prompt)} chars."
            ),
            model="stub",
            provider="local-stub",
        )


settings = get_settings()
settings.service_name = "inference"
app = create_app(settings, routers=[router])
