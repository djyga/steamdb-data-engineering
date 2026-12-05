import pandas as pd
import numpy as np
from pathlib import Path

# on construit le chemain du fichier telcharger 
RAW_DIR = Path(__file__).resolve().parent.parent / "data" / "raw"
FICHIER = RAW_DIR / "steamdb.min.json.gz"
#dosier ou on va mettre les donne une fois tuos est nettoyer 
CLEAN_DIR = RAW_DIR.parent / "clean"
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

# genres écrits différemment selon les sources -> un seul nom
SYNONYMES = {
    "Role-playing (RPG)": "RPG", "Role-playing": "RPG",
    "Sport": "Sports",
    "Free to Play": "Free To Play",
    "Simulator": "Simulation",
    "Platformer": "Platform",
    "Инди": "Indie",
    "Приключенческие игры": "Adventure",
}

# variables pour passe en log
# log1p pour ceux qui peuvent avoir des val 0 comme le prix des jeux gratuit
A_LOG = ["hltb_main_hours", "hltb_complete_hours", "average_playtime_hours",
         "ratio_achevement", "steam_reviews_count", "steamspy_owners"]
A_LOG1P = ["prix_usd", "prix_par_heure", "prix_par_heure_joue", "steam_recent_count"]

#lit le fichier du chemain et transforme en tab penda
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

#on corrige les valeurs pour ;es colonnes qui on le plus de faux 0  on les transformes en inconue (vide) toute ebnf aisant attentions a ne pas supprimer 
#les vrai 0comme pour price_usd enfaite sans ca la suite de l'etude va etre fausse
def corriger_valeurs(df):
    for col in ["hltb_main_hours", "hltb_complete_hours", "average_playtime_hours"]:
        df.loc[df[col] == 0, col] = np.nan

    free2p = df["genres"].apply(lambda g: "Free To Play" in g or "Free to Play" in g)
    prix_a_zero = free2p & df["price_usd"].isna()
    df.loc[prix_a_zero, "price_usd"] = 0

    incoherent = df["hltb_complete_hours"] < df["hltb_main_hours"]
    df.loc[incoherent, "hltb_complete_hours"] = np.nan

    print("jeux Free To Play :", free2p.sum())
    print("prix vides mis à 0 :", prix_a_zero.sum())
    print("complétion incohérente :", incoherent.sum())
    return df

#on applique un filtre et on voit il nous reste combien de jeu et leur nombre d'avis 
def appliquer_filtre(df, garde, nom, bilan):
    suppr = df[~garde]
    df = df[garde]
    bilan.append({
        "filtre": nom,
        "jeux_restants": len(df),
        "jeux_suppr": len(suppr),
        "avis_median_suppr": suppr["steam_reviews_count"].median(),
        "avis_median_gardes": df["steam_reviews_count"].median(),
    })
    return df

#on applique le filtre et on garde que les jeu aui ont que toutes les infos utils a notre etude 
#et affiche le resultat 
def filtrer(df):
    bilan = []
    df = appliquer_filtre(df, df["kind"] == "steam", "jeu Steam", bilan)
    df = appliquer_filtre(df, df["hltb_main_hours"].notna(), "durée htlb connue", bilan)
    df = appliquer_filtre(df, df["average_playtime_hours"].notna(), "temps de jeu connu", bilan)
    df = appliquer_filtre(df, df["steam_reviews_count"] >= 10, "au moins 10 avis", bilan)
    df = appliquer_filtre(df, df["genres"].str.len() > 0, "au moins un genre", bilan)
    df = appliquer_filtre(df, df["price_usd"].notna(), "prix connue", bilan)
    print(pd.DataFrame(bilan).to_string())
    #return df on met une copy pour ne pas avoir les avertissement de pandas 
    return df.copy()

# remplace les genres d'un jeu par leur nomm unifier sans doublons
def unifier(genres):
    resultat = []
    for g in genres:
        nom = SYNONYMES.get(g, g)
        if nom not in resultat:
            resultat.append(nom)
    return resultat


# applique unifier à tous les jeux dela db
def harmoniser_genres(df):
    df["genres"] = df["genres"].apply(unifier)
    return df


# transforme une colonne de liste en colonnes 0/1 
# pour que auqnd on fait ACP et K-means et lanalyse descriminante on puisse travailler directement 
#et on arde seulement les les tag qui sont a un sertain seuil a savoir apres jai mis 1% donc 
def encoder_liste(df, col, prefixe, seuil):
    dummies = df[col].str.join("|").str.get_dummies()
    part = dummies.mean()
    dummies = dummies.loc[:, part >= seuil]
    return dummies.add_prefix(prefixe)

# decoupe le nombre de proprietaires SteamSpy (platofrme qui estime combien de perssone on chaque jeu steam ) donne une borne basse en 5 classes
# de 1 = tres peu de joueurs a 5 = beaucoup de joueurs
def classes_proprietaires(df):
    df["classe_proprietaires"] = pd.cut(
        df["steamspy_owners"],
        bins=[0, 10_000, 75_000, 350_000, 1_500_000, np.inf],
        labels=[1, 2, 3, 4, 5],
    )
    print(df["classe_proprietaires"].value_counts(dropna=False).sort_index().to_string())
    return df

# borne inf de Wilson la part d'avis positif corrigee selon le nombre d'avis
# enfaite cest logique que un 100 % sur 3 avis ca vaut moin que 95  sur 10 000 avis
def wilson(positifs, total, z=1.96):
    p = positifs / total
    centre = p + z**2 / (2 * total)
    marge = z * np.sqrt(p * (1 - p) / total + z**2 / (4 * total**2))
    return (centre - marge) / (1 + z**2 / total)


# on cree des nouvelles variables utiles pour etudier les donnees
# prix en dollar pas en centime, ratio d'achevement(temp joue/dure de histoire) , prix par heure, score de wilson(la note des avis corrige )
def variables_derivees(df):
    df["prix_usd"] = df["price_usd"] / 100
    df["ratio_achevement"] = df["average_playtime_hours"] / df["hltb_main_hours"]
    df["prix_par_heure"] = df["prix_usd"] / df["hltb_main_hours"]
    df["prix_par_heure_joue"] = df["prix_usd"] / df["average_playtime_hours"]
    positifs = df["steam_reviews_percent"] / 100 * df["steam_reviews_count"]
    df["wilson"] = wilson(positifs, df["steam_reviews_count"])
    print(df[["ratio_achevement", "prix_par_heure", "prix_par_heure_joue", "wilson"]].describe().round(2).to_string())
    return df

# passe en log les variable etale  puis les standardise 
# pour que les heures et prix et les nombres d'avis soient comparables dans l'acp et les k-means
def transformer(df):
    for col in A_LOG:
        df["log_" + col] = np.log(df[col])
    for col in A_LOG1P:
        df["log_" + col] = np.log1p(df[col])
    a_standardiser = ["log_" + c for c in A_LOG + A_LOG1P] + ["wilson", "steam_reviews_percent", "metacritic_score"]
    for col in a_standardiser:
        df["z_" + col] = (df[col] - df[col].mean()) / df[col].std()
    return df


# enregistrement des donnees nettoyees dans le dossier  data/clean :
# steam_clean.csv ----> un jeu par ligne avec toute nos variable et aussi les genres en 0/1 etsteam_tags.csv -----> la matrice jeu x tag pour faire lacp sur les tags

def exporter(df, genres_01,categories_01,langues_01, tags_01):
    CLEAN_DIR.mkdir(parents=True, exist_ok=True)
    for col in ["genres", "categories", "tags", "languages"]:
        df[col] = df[col].str.join("|")
    final = pd.concat([df, genres_01,categories_01,langues_01], axis=1)
    final.to_csv(CLEAN_DIR / "steam_clean.csv", index=False)
    tags_01.insert(0, "id", df["id"])
    tags_01.to_csv(CLEAN_DIR / "steam_tags.csv", index=False)
    print("exporté :", final.shape, tags_01.shape)

if __name__ == "__main__":
    df = charger(FICHIER)
    #verifier(df)
    df = selectionner(df)
    print(df.shape)
    #donnee_manquante(df)
    df = corriger_valeurs(df)
    #donnee_manquante(df)
    df=filtrer(df)
    print(df.shape)
    df = harmoniser_genres(df)
    genres_01 = encoder_liste(df, "genres", "genre_", 0.01)
    tags_01 = encoder_liste(df, "tags", "tag_", 0.01)
    categories_01 = encoder_liste(df, "categories", "cat_", 0.01)  
    langues_01 = encoder_liste(df, "languages", "lang_", 0.01)  
    print(genres_01.shape, tags_01.shape)
    df = classes_proprietaires(df)
    df = variables_derivees(df)
    df = transformer(df)
    print(df.shape)
    exporter(df, genres_01, categories_01, langues_01, tags_01)