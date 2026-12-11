from pathlib import Path

import joblib
import pandas as pd
from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier

DATASET_PATH = (
    Path(__file__).resolve().parents[3]
    / "dataset"
    / "2018_Central_Park_Squirrel_Census_-_Squirrel_Data_20261210.csv"
)

FEATURE_COLUMNS = [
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
    "Runs from",
]

CATEGORICAL_COLUMNS = ["Shift", "Age", "Primary Fur Color", "Location"]
BOOLEAN_COLUMNS = [
    "Running",
    "Chasing",
    "Climbing",
    "Eating",
    "Foraging",
    "Kuks",
    "Quaas",
    "Tail flags",
    "Tail twitches",
    "Runs from",
]
NAN_COLUMNS = ["Age", "Location", "Primary Fur Color"]


def load_dataset(path: Path = DATASET_PATH) -> pd.DataFrame:
    return pd.read_csv(path)


def preprocess(df: pd.DataFrame) -> pd.DataFrame:
    df = df[FEATURE_COLUMNS].copy()

    # Traiter "?" comme valeur manquante sur Age
    df["Age"] = df["Age"].replace("?", pd.NA)

    # Drop des NaN sur les colonnes critiques, puis impute du mode si reste
    df = df.dropna(subset=NAN_COLUMNS).copy()
    for col in NAN_COLUMNS:
        if df[col].isna().any():
            df[col] = df[col].fillna(df[col].mode().iloc[0])

    # Booléens -> 0/1
    for col in BOOLEAN_COLUMNS:
        df[col] = df[col].astype(int)

    # Encodage des catégorielles
    for col in CATEGORICAL_COLUMNS:
        encoder = LabelEncoder()
        df[col] = encoder.fit_transform(df[col].astype(str))

    # Coordonnées : virgule décimale → float
    df["X"] = df["X"].astype(str).str.replace(",", ".", regex=False).astype(float)
    df["Y"] = df["Y"].astype(str).str.replace(",", ".", regex=False).astype(float)

    return df

def train(df: pd.DataFrame) -> RandomForestClassifier:
    X = df.drop(columns=["Runs from"])
    y = df["Runs from"]
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.3, random_state=2026)
    model = RandomForestClassifier(n_estimators=100, random_state=2026)
    model.fit(X_train, y_train)
    return model, X_test, y_test

if __name__ == "__main__":
    raw_df = load_dataset()
    df = preprocess(raw_df)
    model, X_test, y_test = train(df)
    print(model.score(X_test, y_test))
    joblib.dump(model, "model.pkl")
