"""RAG tests: run only when the vector DB has been built."""

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

pytestmark = pytest.mark.skipif(
    not (ROOT / "chroma").exists(),
    reason="Vector DB not built (run python rag_setup/build_vector_db.py)",
)


def test_food_search_finds_banana():
    from coach.knowledge import search_foods

    names = [m["food_item"].lower() for m in search_foods("banana", 3)]
    assert any("banana" in n for n in names)


def test_exercise_search_finds_running():
    from coach.knowledge import search_exercises

    hits = search_exercises("running", 3)
    assert any("Running" in h["activity"] or h["category"] == "Running" for h in hits)
    assert all(h["met"] > 0 for h in hits)
