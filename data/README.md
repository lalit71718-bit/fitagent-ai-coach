# Data

| File | What it is | Source / licence |
|---|---|---|
| `calories.csv` | Calories and kJ per 100 g for ~2,200 food items | [Kaggle: Calories in Food Items per 100 grams](https://www.kaggle.com/datasets/kkhandekar/calories-in-food-items-per-100-grams) (CC0) |
| `exercises.csv` | ~65 activities with their MET (Metabolic Equivalent of Task) value | Approximate values compiled from the public *Compendium of Physical Activities* |

Both files are loaded into ChromaDB by `rag_setup/build_vector_db.py`.

**MET quick reference:** calories burned per minute = `MET × 3.5 × body weight (kg) / 200`.
MET values are averages; real energy use varies by person.
