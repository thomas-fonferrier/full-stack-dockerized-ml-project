import os
from pathlib import Path

import fastapi as fa
import pandas as pd
import joblib
import uvicorn
from pymongo import MongoClient

MODEL_PATH = Path(__file__).resolve().parents[2] / "model.pkl"
MONGO_HOST = os.getenv("MONGO_HOST", "localhost")
MONGO_PORT = int(os.getenv("MONGO_PORT", "27017"))

app = fa.FastAPI()
mongo_client = MongoClient(MONGO_HOST, MONGO_PORT)
db = mongo_client["squirrel_db"]
collection = db["squirrel_collection"]

model = joblib.load(MODEL_PATH)

FEATURE_ORDER = [
    "X",
    "Y",
    "Shift",
    "Date",
    "Age",
    "Primary Fur Color",
    "Location",
    "Running",
    "Chasing",
    "Climbing",
    "Eating",
    "Foraging",
    "Kuks",
    "Quaas",
    "Tail flags",
    "Tail twitches",
]


@app.get("/squirrels")
def read_root():
    squirrels = []
    for doc in collection.find({}):
        doc["_id"] = str(doc["_id"])
        squirrels.append(doc)
    return {
        "message": "All squirrels created in the database",
        "squirrels": squirrels,
    }


@app.post("/new_squirrel")
def new_squirrel(squirrel: dict):
    features = pd.DataFrame([[squirrel[col] for col in FEATURE_ORDER]], columns=FEATURE_ORDER)
    runs_from = int(model.predict(features)[0])
    squirrel["runs_from"] = runs_from
    inserted = collection.insert_one(squirrel)
    response_squirrel = {**squirrel, "_id": str(inserted.inserted_id)}
    return {
        "message": "Squirrel created successfully",
        "squirrel": response_squirrel,
    }


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=int(os.getenv("PORT", "8000")))
