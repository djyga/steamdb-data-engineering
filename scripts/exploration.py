import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# dossier ou sont les donnees nettoyees et dossier et enregistrement des graphiques
CLEAN_DIR = Path(__file__).resolve().parent.parent / "data" / "clean"
FIG_DIR = Path(__file__).resolve().parent.parent / "figures"

# variables quantitatives que on compare entre elles et pour les ar etallee on prend la version log sinon 
# les donees des GRAND JEU tres populaire fausse le resultat des correlations 
VARIABLES =[
    "log_hltb_main_hours", "log_hltb_comsplete_hours", "log_average_playtime_hours",
    "log_ratio_achevement", "log_steam_reviews_count", "log_steamspy_owners",
    "log_steam_recent_count", "log_prix_usd",
    "steam_reviews_percent", "steam_recent_percent", "wilson",
    "metacritic_score", "metacritic_user_score", "achievements",
    "discount_percent", "log_prix_par_heure", "log_prix_par_heure_joue",
]

# lit le fichier nettoyee en csv apres la preparation et le transforme sous la forem de tab pandas
def charger():
    return pd.read_csv(CLEAN_DIR / "steam_clean.csv")

# calcule les correlations entre 2 variable pair a pair 
#si 0 alors il y aps de lien si 1 donc lien fort les 2 sont aumente au meme temp si -1 l'un augmente lautre diminue 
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

if __name__ == "__main__":
    df = charger()
    print(df.shape)
    corr = matrice_correlation(df)