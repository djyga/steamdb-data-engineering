import pandas as pd
import matplotlib.pyplot as plt
from const import VARIABLES, CLEAN_DIR, FIG_DIR, GENRES_DISCRIMINANTE

# Lit le fichier nettoyée en csv après la préparation et le transforme sous la forme de tab pandas
def charger():
    return pd.read_csv(CLEAN_DIR / "steam_clean.csv")
#calcule la correlation entre chaque pair de var si 0 pas de lien
#si cest 1 les deux augmentent enssemble si -1 l'une augmente ;autre diminue
#on affiche la matrice de correlation et on lenregistre 
def matrice_correlation(df):
    corr = df[VARIABLES].corr()
    print(corr.round(2).to_string())
    FIG_DIR.mkdir(exist_ok=True)
    plt.figure(figsize=(10, 8))
    plt.imshow(corr, cmap="coolwarm", vmin=-1, vmax=1)
    plt.colorbar()
    plt.xticks(range(len(VARIABLES)), VARIABLES, rotation=90)
    plt.yticks(range(len(VARIABLES)), VARIABLES)
    plt.tight_layout()
    plt.savefig(FIG_DIR / "correlation.png")
    plt.close()
    return corr

# Donne à chaque jeu son genre principal parmis les 7 discriminante 
# On assigne le genre le plus rare à chaque jeu
# Retourne le dataFrame avec un genre assigné à tous les jeux
def genre_principal(df):
    df["genre_principal"] = None
    for genre in reversed(GENRES_DISCRIMINANTE):
        df.loc[df["genre_" + genre] == 1, "genre_principal"] = genre
    print(df["genre_principal"].value_counts().to_string())
    return df