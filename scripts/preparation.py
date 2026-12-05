import pandas as pd
import numpy as np
from pathlib import Path

# on construit le chemain du fichier telcharger 
RAW_DIR = Path(__file__).resolve().parent.parent / "data" / "raw"
FICHIER = RAW_DIR / "steamdb.min.json.gz"

#on garde que les colonne que l'on a besoin les autres sont inutiles soit des liens image ou casi vide
COLONNES = [
    "id", "kind", "name", "steam_appid", "release_date",
    "price_usd", "discount_percent",
    "genres", "categories", "tags", "languages", "achievements",
    "steam_reviews_percent", "steam_reviews_count",
    "steam_recent_percent", "steam_recent_count",
    "steamspy_owners", "average_playtime_hours", "average_playtime_source",
    "hltb_main_hours", "hltb_complete_hours",
    "metacritic_score", "metacritic_user_score",
]

#lit le fichier du chemain et transdoeme en tab penda
def charger(chemin):
    return pd.read_json(chemin, compression="gzip")


def verifier(df):
    #on verifie le nombre de ligne et de colonne 
    print(df.shape)
    #affiche le type de chaque colonne
    print(df.dtypes)
    #on calcule le taux de valeur manquantes
    print(df.isna().mean().sort_values().round(3).to_string())
    #donne le genre du 1er jeu un jeu peux en avoir plusieur du coup ces une liste
    print(df["genres"].iloc[0], type(df["genres"].iloc[0]))
    

#renvoie un tab avec ls colonnes seulement puis le copy est pour que pandas ne met pas davertissement apres
def selectionner(df):
    return df[COLONNES].copy()

#enfaite ca va nous donner des donee manquante pour chaque colonen on voie combien de cases vallent 0 et combien contiennent des liste vides 
def donnee_manquante(df):
    numeriques = df.select_dtypes("number").columns
    resume = pd.DataFrame({
        "nb_zeros": (df[numeriques] == 0).sum(),
        "nb_vides": df[numeriques].isna().sum(),
    })
    print(resume.to_string())
    for col in ["genres", "categories", "tags", "languages"]:
        print(col, "listes vides :", (df[col].str.len() == 0).sum())

if __name__ == "__main__":
    df = charger(FICHIER)
    verifier(df)
    df = selectionner(df)
    print(df.shape)
    donnee_manquante(df)