"""RAG layer: semantic search over the ChromaDB collections.

The database is created by `python rag_setup/build_vector_db.py`.
Collections are opened lazily so that importing this module never fails
(e.g. in CI or tests) when the database has not been built yet.
"""

from functools import lru_cache

from coach.config import (
    CHROMA_DIR,
    EMBEDDING_CACHE_DIR,
    EXERCISE_COLLECTION,
    NUTRITION_COLLECTION,
)


def use_project_model_cache() -> None:
    """Store Chroma's embedding model (~80 MB) inside the project folder.

    By default it goes to ~/.cache, which hosts like Render do not keep
    between the build step and runtime, so it would be re-downloaded on the
    first user question.
    """
    from chromadb.utils.embedding_functions.onnx_mini_lm_l6_v2 import (
        ONNXMiniLM_L6_V2,
    )

    ONNXMiniLM_L6_V2.DOWNLOAD_PATH = EMBEDDING_CACHE_DIR / ONNXMiniLM_L6_V2.MODEL_NAME


@lru_cache(maxsize=None)
def _collection(name: str):
    import chromadb

    if not CHROMA_DIR.exists():
        raise RuntimeError(
            "Vector database not found. Run: python rag_setup/build_vector_db.py"
        )
    use_project_model_cache()
    client = chromadb.PersistentClient(path=str(CHROMA_DIR))
    return client.get_collection(name=name)


def warm_up() -> None:
    """Open both collections and load the embedding model once, up front."""
    search_foods("apple", 1)
    search_exercises("walking", 1)


def search_foods(query: str, max_results: int = 3) -> list[dict]:
    """Return the closest food items with their calories per 100 g."""
    results = _collection(NUTRITION_COLLECTION).query(
        query_texts=[query], n_results=max_results
    )
    return list(results["metadatas"][0])


def search_exercises(query: str, max_results: int = 3) -> list[dict]:
    """Return the closest activities with their MET values."""
    results = _collection(EXERCISE_COLLECTION).query(
        query_texts=[query], n_results=max_results
    )
    return list(results["metadatas"][0])
