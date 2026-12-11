"""Central configuration: environment variables, paths and LLM provider.

Two providers are supported:
- LLM_PROVIDER=openai (default) -> needs OPENAI_API_KEY (paid)
- LLM_PROVIDER=gemini           -> needs GEMINI_API_KEY (free tier at
  https://aistudio.google.com/apikey). Gemini is used through its
  OpenAI-compatible endpoint, so all agent code stays the same.
"""

import logging
import os
from pathlib import Path

import dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent
dotenv.load_dotenv(PROJECT_ROOT / ".env")

# HTTP client logs include full request URLs, and the Exa URL contains the
# API key. Only log warnings so secrets never end up in server logs.
for _name in ("httpx", "httpx2", "httpcore", "mcp.client.streamable_http"):
    logging.getLogger(_name).setLevel(logging.WARNING)

DATA_DIR = PROJECT_ROOT / "data"
CHROMA_DIR = PROJECT_ROOT / "chroma"
EMBEDDING_CACHE_DIR = PROJECT_ROOT / ".cache" / "onnx_models"
MEMORY_DB = PROJECT_ROOT / "conversation_history.db"

EXA_API_KEY = os.getenv("EXA_API_KEY", "").strip()

NUTRITION_COLLECTION = "nutrition_db"
EXERCISE_COLLECTION = "exercise_db"

GEMINI_BASE_URL = "https://generativelanguage.googleapis.com/v1beta/openai/"

LLM_PROVIDER = os.getenv("LLM_PROVIDER", "openai").strip().lower()
if LLM_PROVIDER not in ("openai", "gemini"):
    raise ValueError("LLM_PROVIDER must be 'openai' or 'gemini'")

_DEFAULT_MODELS = {
    "openai": os.getenv("OPENAI_DEFAULT_MODEL", "gpt-5-nano"),
    "gemini": "gemini-flash-latest",
}
MODEL = os.getenv("LLM_MODEL", "").strip() or _DEFAULT_MODELS[LLM_PROVIDER]


def _configure_gemini() -> None:
    from agents import (
        set_default_openai_api,
        set_default_openai_client,
        set_tracing_disabled,
    )
    from openai import AsyncOpenAI

    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        # Don't crash on import (e.g. while building the vector DB);
        # requests will fail with a clear auth error until a key is set.
        print(
            "WARNING: LLM_PROVIDER=gemini but GEMINI_API_KEY is not set. "
            "Get a free key at https://aistudio.google.com/apikey"
        )
        api_key = "missing-gemini-key"
    # Fail fast instead of hanging: 90 s per request, 2 retries (e.g. on rate limits)
    client = AsyncOpenAI(
        base_url=GEMINI_BASE_URL, api_key=api_key, timeout=90, max_retries=2
    )
    set_default_openai_client(client, use_for_tracing=False)
    # Gemini supports the Chat Completions API, not the Responses API
    set_default_openai_api("chat_completions")
    # Traces are uploaded to OpenAI, which needs an OpenAI key
    set_tracing_disabled(True)


if LLM_PROVIDER == "gemini":
    _configure_gemini()
