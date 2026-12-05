import pandas as pd
import numpy as np
from pathlib import Path

RAW_DIR = Path(__file__).resolve().parent.parent / "data" / "raw"
FICHIER = RAW_DIR / "steamdb.min.json.gz"


def charger(chemin):
    return pd.read_json(chemin, compression="gzip")


def verifier(df):
    print(df.shape)
    print(df.dtypes)
    print(df.isna().mean().sort_values().round(3).to_string())
    print(df["genres"].iloc[0], type(df["genres"].iloc[0]))


if __name__ == "__main__":
    df = charger(FICHIER)
    verifier(df)