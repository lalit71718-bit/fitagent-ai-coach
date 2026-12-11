"""Build the ChromaDB vector database from the CSV files in /data.

Usage (from the project root):
    python rag_setup/build_vector_db.py

Creates two collections in ./chroma:
    nutrition_db  - food items with calories per 100 g
    exercise_db   - activities with MET values
The first run downloads a small embedding model (~80 MB).
"""

import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import chromadb  # noqa: E402

from coach.knowledge import use_project_model_cache  # noqa: E402
from coach.config import (  # noqa: E402
    CHROMA_DIR,
    DATA_DIR,
    EXERCISE_COLLECTION,
    NUTRITION_COLLECTION,
)


def to_number(text: str) -> float:
    """'62 cal' -> 62.0"""
    return float(text.split()[0])


def load_foods() -> tuple[list[str], list[dict]]:
    docs, metas = [], []
    with open(DATA_DIR / "calories.csv", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            cals = to_number(row["Cals_per100grams"])
            kj = to_number(row["KJ_per100grams"])
            docs.append(
                f"Food: {row['FoodItem']}\nCategory: {row['FoodCategory']}\n"
                f"Calories: {cals:g} kcal per 100g ({kj:g} kJ)"
            )
            metas.append(
                {
                    "food_item": row["FoodItem"],
                    "food_category": row["FoodCategory"],
                    "calories_per_100g": cals,
                }
            )
    return docs, metas


def load_exercises() -> tuple[list[str], list[dict]]:
    docs, metas = [], []
    with open(DATA_DIR / "exercises.csv", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            met = float(row["MET"])
            docs.append(
                f"Activity: {row['Activity']}\nCategory: {row['Category']}\n"
                f"Intensity: {row['Intensity']}\nMET: {met:g}"
            )
            metas.append(
                {
                    "activity": row["Activity"],
                    "category": row["Category"],
                    "intensity": row["Intensity"],
                    "met": met,
                }
            )
    return docs, metas


def rebuild(client, name: str, docs: list[str], metas: list[dict]) -> None:
    try:
        client.delete_collection(name)
    except Exception:
        pass  # collection did not exist yet
    collection = client.create_collection(name)
    batch = 500
    for start in range(0, len(docs), batch):
        end = start + batch
        collection.add(
            ids=[f"{name}-{i}" for i in range(start, min(end, len(docs)))],
            documents=docs[start:end],
            metadatas=metas[start:end],
        )
    print(f"  {name}: {collection.count()} documents")


def main() -> None:
    print(f"Building vector database in {CHROMA_DIR} ...")
    use_project_model_cache()
    client = chromadb.PersistentClient(path=str(CHROMA_DIR))
    rebuild(client, NUTRITION_COLLECTION, *load_foods())
    rebuild(client, EXERCISE_COLLECTION, *load_exercises())

    # Quick smoke test
    hit = client.get_collection(NUTRITION_COLLECTION).query(
        query_texts=["banana"], n_results=1
    )
    print("Sample query 'banana' ->", hit["metadatas"][0][0])
    print("Done.")


if __name__ == "__main__":
    main()
