"""Central configuration: environment variables, paths and LLM provider.

Three providers are supported:
- LLM_PROVIDER=openai (default) -> OPENAI_API_KEY (paid)
- LLM_PROVIDER=gemini           -> GEMINI_API_KEY (free tier)
- LLM_PROVIDER=groq             -> GROQ_API_KEY   (free tier, fast)
Gemini and Groq are used through their OpenAI-compatible endpoints, so all
agent code stays the same.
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

# OpenAI-compatible providers. Each needs its own API key env var.
PROVIDERS = {
    "openai": {
        "key_env": "OPENAI_API_KEY",
        "base_url": None,  # the OpenAI SDK default
        "model": os.getenv("OPENAI_DEFAULT_MODEL", "gpt-5-nano"),
        "signup": "https://platform.openai.com/api-keys",
    },
    "gemini": {
        "key_env": "GEMINI_API_KEY",
        "base_url": "https://generativelanguage.googleapis.com/v1beta/openai/",
        "model": "gemini-flash-latest",
        "signup": "https://aistudio.google.com/apikey",
    },
    "groq": {
        "key_env": "GROQ_API_KEY",
        "base_url": "https://api.groq.com/openai/v1",
        "model": "openai/gpt-oss-120b",
        "signup": "https://console.groq.com/keys",
    },
}

LLM_PROVIDER = os.getenv("LLM_PROVIDER", "openai").strip().lower()
if LLM_PROVIDER not in PROVIDERS:
    raise ValueError(f"LLM_PROVIDER must be one of {sorted(PROVIDERS)}")

# The model *name*, e.g. "openai/gpt-oss-120b". Agents use MODEL below.
MODEL_NAME = os.getenv("LLM_MODEL", "").strip() or PROVIDERS[LLM_PROVIDER]["model"]
# What agents get as `model=`. For OpenAI it is just the name; for other
# providers it becomes a model object (see below).
MODEL = MODEL_NAME

# Free tiers allow few requests per minute. On "429 Too Many Requests" the
# OpenAI client waits (honouring the provider's Retry-After) and retries.
MAX_RETRIES = int(os.getenv("LLM_MAX_RETRIES", "5"))


def _configure_compatible_provider(provider: str):
    """Route all agents to an OpenAI-compatible provider (Gemini, Groq).

    Returns a model object. Passing an object instead of a plain string matters:
    the Agents SDK reads a name like "openai/gpt-oss-120b" as
    "<provider>/<model>" and would strip the "openai/" prefix that Groq needs.
    """
    from agents import (
        OpenAIChatCompletionsModel,
        set_default_openai_api,
        set_default_openai_client,
        set_tracing_disabled,
    )
    from openai import AsyncOpenAI

    cfg = PROVIDERS[provider]
    api_key = os.getenv(cfg["key_env"], "").strip()
    if not api_key:
        # Don't crash on import (e.g. while building the vector DB);
        # requests will fail with a clear auth error until a key is set.
        print(
            f"WARNING: LLM_PROVIDER={provider} but {cfg['key_env']} is not set. "
            f"Get a free key at {cfg['signup']}"
        )
        api_key = f"missing-{provider}-key"
    client = AsyncOpenAI(
        base_url=cfg["base_url"], api_key=api_key, timeout=90, max_retries=MAX_RETRIES
    )
    set_default_openai_client(client, use_for_tracing=False)
    # These providers support the Chat Completions API, not the Responses API
    set_default_openai_api("chat_completions")
    # Traces are uploaded to OpenAI, which needs an OpenAI key
    set_tracing_disabled(True)
    return OpenAIChatCompletionsModel(model=MODEL_NAME, openai_client=client)


if LLM_PROVIDER != "openai":
    MODEL = _configure_compatible_provider(LLM_PROVIDER)
