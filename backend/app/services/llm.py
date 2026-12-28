"""Configurable server-side LLM provider abstraction.

Supports:
- Gemini API (via REST httpx call with x-goog-api-key header, timeouts, daily cap, input cap)
- Transparent Structured Tool Engine mode when GEMINI_API_KEY is unset, cap reached, or call fails.
Never fabricates API success or disguises deterministic summaries as live LLM output.
"""
from __future__ import annotations

import logging
import threading
from datetime import UTC, datetime
from typing import Any

import httpx

from app.config import settings

logger = logging.getLogger(__name__)

_USAGE_LOCK = threading.Lock()
_DAILY_USAGE: dict[str, int] = {}  # YYYY-MM-DD -> count


def _today_key() -> str:
    return datetime.now(UTC).strftime("%Y-%m-%d")


def get_daily_gemini_usage() -> int:
    with _USAGE_LOCK:
        return _DAILY_USAGE.get(_today_key(), 0)


def _try_consume_daily_quota() -> bool:
    with _USAGE_LOCK:
        k = _today_key()
        used = _DAILY_USAGE.get(k, 0)
        if used >= settings.gemini_daily_limit:
            return False
        _DAILY_USAGE[k] = used + 1
        return True


def active_llm_mode() -> dict[str, Any]:
    used = get_daily_gemini_usage()
    if settings.llm_provider == "gemini" and settings.is_gemini_configured:
        if used >= settings.gemini_daily_limit:
            return {
                "provider": "structured_fallback",
                "model": "deterministic-tool-engine-v1",
                "mode_label": "Structured Tool Engine (daily live AI cap reached — zero overages)",
                "live_llm": False,
                "daily_usage": used,
                "daily_limit": settings.gemini_daily_limit,
            }
        return {
            "provider": "gemini",
            "model": settings.gemini_model,
            "mode_label": f"Live Gemini API ({settings.gemini_model})",
            "live_llm": True,
            "daily_usage": used,
            "daily_limit": settings.gemini_daily_limit,
        }
    return {
        "provider": "structured_fallback",
        "model": "deterministic-tool-engine-v1",
        "mode_label": "Structured Tool Engine (No server-side LLM key configured — real SQL/RAG/forecasting)",
        "live_llm": False,
        "daily_usage": 0,
        "daily_limit": settings.gemini_daily_limit,
    }


def synthesize_with_gemini(system_prompt: str, user_prompt: str) -> tuple[str | None, str | None]:
    """Call Gemini generateContent REST endpoint safely from the server side.

    Returns (text_or_none, fallback_reason_or_none).
    Uses x-goog-api-key header so secrets never appear in request URLs or logs.
    """
    if not settings.is_gemini_configured:
        return None, "no_key_configured"
    if not _try_consume_daily_quota():
        return None, "daily_limit_reached"

    trimmed_user = (user_prompt or "")[: settings.gemini_max_input_chars]
    url = (
        f"https://generativelanguage.googleapis.com/v1beta/models/"
        f"{settings.gemini_model}:generateContent"
    )
    payload = {
        "system_instruction": {"parts": [{"text": system_prompt}]},
        "contents": [{"role": "user", "parts": [{"text": trimmed_user}]}],
        "generationConfig": {"temperature": 0.2, "maxOutputTokens": 1000},
    }
    headers = {"x-goog-api-key": settings.gemini_api_key.strip()}
    try:
        with httpx.Client(timeout=settings.gemini_timeout_seconds) as client:
            resp = client.post(url, headers=headers, json=payload)
            resp.raise_for_status()
            data = resp.json()
            candidates = data.get("candidates", [])
            if candidates:
                parts = candidates[0].get("content", {}).get("parts", [])
                out = "".join(p.get("text", "") for p in parts).strip()
                if out:
                    return out, None
            return None, "empty_response"
    except httpx.TimeoutException:
        logger.warning("Gemini API timed out after %.1fs; using structured tool output.", settings.gemini_timeout_seconds)
        return None, "timeout"
    except httpx.HTTPStatusError as exc:
        logger.warning("Gemini API HTTP %s; using structured tool output.", exc.response.status_code)
        return None, f"http_{exc.response.status_code}"
    except Exception as exc:
        logger.warning("Gemini API call failed (%s); using structured tool output.", type(exc).__name__)
        return None, "request_error"
