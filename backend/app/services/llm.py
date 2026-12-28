"""Configurable server-side LLM provider abstraction.

Supports:
- Gemini API (via REST httpx call — zero extra heavy SDK issues, strict key isolation)
- Transparent Structured Tool Engine mode when GEMINI_API_KEY is not configured.
Never fabricates API success or disguises deterministic summaries as live LLM output.
"""
from __future__ import annotations

import logging
from typing import Any

import httpx

from app.config import settings

logger = logging.getLogger(__name__)


def active_llm_mode() -> dict[str, Any]:
    if settings.llm_provider == "gemini" and settings.is_gemini_configured:
        return {
            "provider": "gemini",
            "model": settings.gemini_model,
            "mode_label": f"Live Gemini API ({settings.gemini_model})",
            "live_llm": True,
        }
    return {
        "provider": "structured_fallback",
        "model": "deterministic-tool-engine-v1",
        "mode_label": "Structured Tool Engine (No server-side LLM key configured — real SQL/RAG/forecasting)",
        "live_llm": False,
    }


def synthesize_with_gemini(system_prompt: str, user_prompt: str) -> str | None:
    """Call Gemini generateContent REST endpoint safely from the server side."""
    if not settings.is_gemini_configured:
        return None
    url = (
        f"https://generativelanguage.googleapis.com/v1beta/models/"
        f"{settings.gemini_model}:generateContent"
    )
    payload = {
        "system_instruction": {"parts": [{"text": system_prompt}]},
        "contents": [{"role": "user", "parts": [{"text": user_prompt}]}],
        "generationConfig": {"temperature": 0.2, "maxOutputTokens": 1200},
    }
    try:
        with httpx.Client(timeout=20.0) as client:
            resp = client.post(url, params={"key": settings.gemini_api_key}, json=payload)
            resp.raise_for_status()
            data = resp.json()
            candidates = data.get("candidates", [])
            if candidates:
                parts = candidates[0].get("content", {}).get("parts", [])
                return "".join(p.get("text", "") for p in parts).strip() or None
    except Exception as exc:
        logger.warning("Gemini API call failed; falling back to structured tool output: %s", exc)
    return None
