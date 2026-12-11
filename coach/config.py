"""Central configuration: environment variables, paths and model name."""

import os
from pathlib import Path

import dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent
dotenv.load_dotenv(PROJECT_ROOT / ".env")

DATA_DIR = PROJECT_ROOT / "data"
CHROMA_DIR = PROJECT_ROOT / "chroma"
MEMORY_DB = PROJECT_ROOT / "conversation_history.db"

MODEL = os.getenv("OPENAI_DEFAULT_MODEL", "gpt-5-nano")
EXA_API_KEY = os.getenv("EXA_API_KEY", "").strip()

NUTRITION_COLLECTION = "nutrition_db"
EXERCISE_COLLECTION = "exercise_db"
