"""Model-agnostic LLM calls via LiteLLM."""
import json
import os
import re
import time
from pathlib import Path

from dotenv import load_dotenv
import litellm

load_dotenv(Path(__file__).parent / ".env")

DEFAULT_MODEL = "groq/llama-3.1-8b-instant"
MAX_TOKENS = 700
TEMPERATURE = 0.2
MAX_RETRIES = 2
RETRY_DELAY_SEC = 1.0

# Reduce LiteLLM log noise in CLI / Streamlit
litellm.suppress_debug_info = True


class LLMQuotaExceeded(Exception):
    """Raised when the provider rate limit / quota is hit — stop immediately."""


def get_model() -> str:
    return (os.getenv("LLM_MODEL") or DEFAULT_MODEL).strip()


def _model_needs_api_key(model: str) -> bool:
    lower = model.lower()
    if lower.startswith("ollama/") or lower.startswith("ollama_chat/"):
        return False
    return True


def _has_key_for_model(model: str) -> bool:
    lower = model.lower()
    if lower.startswith("groq/"):
        return bool(os.getenv("GROQ_API_KEY"))
    if lower.startswith("openai/") or lower.startswith("gpt-"):
        return bool(os.getenv("OPENAI_API_KEY"))
    if lower.startswith("anthropic/") or lower.startswith("claude"):
        return bool(os.getenv("ANTHROPIC_API_KEY"))
    if lower.startswith("ollama/") or lower.startswith("ollama_chat/"):
        return True
    # Generic OpenAI-compatible endpoint
    if os.getenv("OPENAI_API_KEY"):
        return True
    if os.getenv("GROQ_API_KEY"):
        return True
    if os.getenv("ANTHROPIC_API_KEY"):
        return True
    return False


def is_configured() -> bool:
    model = get_model()
    if not _model_needs_api_key(model):
        return True
    return _has_key_for_model(model)


def configuration_hint() -> str:
    model = get_model()
    return (
        f"LLM not configured for model `{model}`. "
        "Set LLM_MODEL and the matching provider API key in .env — see .env.example."
    )


def _is_quota_error(exc: Exception) -> bool:
    msg = str(exc).lower()
    return "429" in msg or "rate_limit" in msg or "rate limit" in msg


def _quota_message(exc: Exception) -> str:
    text = str(exc)
    wait = re.search(r"try again in ([\d]+m[\d.]+s)", text, re.IGNORECASE)
    provider = get_model().split("/")[0]
    if wait:
        return (
            f"LLM quota reached for {provider} — resets in about {wait.group(1)}. "
            "Wait and try again, or switch LLM_MODEL in .env."
        )
    return (
        f"LLM quota or rate limit reached ({provider}). "
        "Wait a few minutes, or try a different LLM_MODEL."
    )


def _parse_json_response(raw: str) -> dict | None:
    text = (raw or "").strip()
    text = re.sub(r"^```(?:json)?\s*", "", text, flags=re.IGNORECASE)
    text = re.sub(r"\s*```$", "", text).strip()
    try:
        item = json.loads(text)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", text, re.DOTALL)
        if not match:
            return None
        try:
            item = json.loads(match.group())
        except json.JSONDecodeError:
            return None

    if isinstance(item, list) and item:
        item = item[0]
    return item if isinstance(item, dict) else None


def complete_json(prompt: str) -> dict | None:
    """Call the configured model and parse a JSON object from the response."""
    if not is_configured():
        return None

    model = get_model()
    kwargs = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": MAX_TOKENS,
        "temperature": TEMPERATURE,
    }

    # JSON mode — supported by Groq, OpenAI; LiteLLM drops it for unsupported models
    kwargs["response_format"] = {"type": "json_object"}

    last_error: Exception | None = None
    for attempt in range(MAX_RETRIES):
        try:
            response = litellm.completion(**kwargs)
            content = response.choices[0].message.content
            return _parse_json_response(content)
        except Exception as exc:
            last_error = exc
            if _is_quota_error(exc):
                raise LLMQuotaExceeded(_quota_message(exc)) from exc
            print(f"    LLM error (attempt {attempt + 1}): {exc}")
            time.sleep(RETRY_DELAY_SEC * (attempt + 1))

    if last_error:
        print(f"    LLM failed after {MAX_RETRIES} attempts: {last_error}")
    return None
