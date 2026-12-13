import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path
import numpy as np
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score

# dossier ou sont les donnees nettoyees et dossier et enregistrement des graphiques
CLEAN_DIR = Path(__file__).resolve().parent.parent / "data" / "clean"
FIG_DIR = Path(__file__).resolve().parent.parent / "figures"

# variables quantitatives que on compare entre elles et pour les ar etallee on prend la version log sinon 
# les donees des GRAND JEU tres populaire fausse le resultat des correlations 
VARIABLES =[
    "log_hltb_main_hours", "log_hltb_complete_hours", "log_average_playtime_hours",
    "log_ratio_achevement", "log_steam_reviews_count", "log_steamspy_owners",
    "log_steam_recent_count", "log_prix_usd",
    "steam_reviews_percent", "steam_recent_percent", "wilson",
    "metacritic_score", "metacritic_user_score", "achievements",
    "discount_percent", "log_prix_par_heure", "log_prix_par_heure_joue",
]

# variable pour l'acp on enleve celle qui font doublon
# et celles avec trop de vides ou qui n'apportent rien 
VARIABLES_ACP = [
    "log_hltb_main_hours", "log_average_playtime_hours",
    "log_steam_reviews_count", "log_steam_recent_count",
    "log_prix_usd", "wilson", "steam_recent_percent",
]

#var pour le k-means
VARIABLES_KMEANS = ["log_hltb_main_hours", "log_ratio_achevement", "log_prix_usd", "wilson"]

#genres croisee avec les clusters a la fin
GENRES_CROISEMENT = ["genre_Action", "genre_Adventure", "genre_RPG", "genre_Strategy",
                     "genre_Simulation", "genre_Casual", "genre_Indie", "genre_Free To Play"]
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

#on calcule lacp sur les variable quantitatives
#on enleve les jeux avec une case vide on fait la standardisation moyenne a o ecart-type a 1pour que toutes les variables comptent pareil
# uis on affiche le % d'inertie de chaque axe et la correlation de chaque variable avec les 3 premiers axes
def acp(df):
    donnees = df[VARIABLES_ACP].dropna()
    z = StandardScaler().fit_transform(donnees)
    modele = PCA()
    coords = modele.fit_transform(z)
    noms_axes = ["axe" + str(i + 1) for i in range(len(VARIABLES_ACP))]
    inertie = pd.DataFrame({
        "inertie_%": modele.explained_variance_ratio_ * 100,
        "cumul_%": modele.explained_variance_ratio_.cumsum() * 100,
    }, index=noms_axes)
    print(len(donnees), "jeux dans l'acp")
    print(inertie.round(1).to_string())
    correlations = pd.DataFrame(modele.components_.T * np.sqrt(modele.explained_variance_),
                                index=VARIABLES_ACP, columns=noms_axes)
    print(correlations.iloc[:, :3].round(2).to_string())
    return modele, coords, correlations

# dessine les 2 graphiques de l'acp et les enregistre dans figures
# bouli le % d'inertie de chaque axe en barres et le cumul en rouge pour voir combien d'axes garder
#cercle des correlations une fleche par variable sur les axes 1 et 2
# plus la fleche est longue plus la variable est bien representee, deux fleches prochesveux dire que les var sont liee
def graphiques_acp(modele, correlations):
    FIG_DIR.mkdir(exist_ok=True)
    inertie = modele.explained_variance_ratio_ * 100
    axes = range(1, len(inertie) + 1)

    plt.figure(figsize=(7, 4))
    plt.bar(axes, inertie, color="steelblue")
    plt.plot(axes, inertie.cumsum(), marker="o", color="red")
    plt.axhline(80, linestyle="--", color="grey")
    plt.xlabel("axe")
    plt.ylabel("% d'inertie")
    plt.title("Eboulis des valeurs propres")
    plt.tight_layout()
    plt.savefig(FIG_DIR / "acp_eboulis.png")
    plt.close()

    fig, ax = plt.subplots(figsize=(7, 7))
    ax.add_patch(plt.Circle((0, 0), 1, fill=False, color="grey"))
    for nom in correlations.index:
        x = correlations.loc[nom, "axe1"]
        y = correlations.loc[nom, "axe2"]
        ax.arrow(0, 0, x, y, head_width=0.03, length_includes_head=True, color="steelblue")
        ax.text(x * 1.12, y * 1.12, nom, ha="center", fontsize=8)
    ax.axhline(0, color="grey", linewidth=0.5)
    ax.axvline(0, color="grey", linewidth=0.5)
    ax.set_xlim(-1.2, 1.2)
    ax.set_ylim(-1.2, 1.2)
    ax.set_aspect("equal")
    ax.set_xlabel("axe 1 (" + str(round(inertie[0], 1)) + " %)")
    ax.set_ylabel("axe 2 (" + str(round(inertie[1], 1)) + " %)")
    ax.set_title("Cercle des correlations")
    plt.tight_layout()
    plt.savefig(FIG_DIR / "acp_cercle.png")
    plt.close()

#on teste k de 2 a 8 pour choisir le nombre de cluster optimal
#coude cad on regarde ou l'inertie arrete de baisser fort
#silhouette est entre -1 et 1plus c'est haut plus les clustre sont bien separe
def choisir_k(df):
    z = StandardScaler().fit_transform(df[VARIABLES_KMEANS].dropna())
    liste_k = list(range(2, 9))
    inerties = []
    silhouettes = []
    for k in liste_k:
        modele = KMeans(n_clusters=k, n_init=10, random_state=42).fit(z)
        inerties.append(modele.inertia_)
        silhouettes.append(silhouette_score(z, modele.labels_))      
        print("k =", k, " inertie =", round(modele.inertia_), " silhouette =", round(silhouettes[-1], 3))
    FIG_DIR.mkdir(exist_ok=True)
    fig, (gauche, droite) = plt.subplots(1, 2, figsize=(11, 4))
    gauche.plot(liste_k, inerties, marker="o")
    gauche.set_title("Methode du coude")
    gauche.set_xlabel("nombre de clusters k")
    gauche.set_ylabel("inertie intra-cluster")
    droite.plot(liste_k, silhouettes, marker="o", color="red")
    droite.set_title("Score de silhouette")
    droite.set_xlabel("nombre de clusters k")
    plt.tight_layout()
    plt.savefig(FIG_DIR / "kmeans_choix_k.png")
    plt.close()


#kmeans avec le k que on a choisi just avantet aussi on ajoute une colonne cluster au tableau
#puis on decrit chaque cluster avec les mediane et on regarde les proportino de chaque genre dedan
def kmeans(df, k):
    donnees = df[VARIABLES_KMEANS].dropna()
    z = StandardScaler().fit_transform(donnees)
    modele = KMeans(n_clusters=k, n_init=10, random_state=42).fit(z)
    df.loc[donnees.index, "cluster"] = modele.labels_
    profil = df.groupby("cluster")[["hltb_main_hours", "average_playtime_hours", "ratio_achevement", "prix_usd", "wilson"]].median()
    profil["nb_jeux"] = df["cluster"].value_counts()
    print(profil.round(2).to_string())
    genres = df.groupby("cluster")[GENRES_CROISEMENT].mean() * 100
    print(genres.round(0).T.to_string())
    return df

if __name__ == "__main__":
    df = charger()
    print(df.shape)
    corr = matrice_correlation(df)
    modele, coords, correlations = acp(df)
    graphiques_acp(modele, correlations)
    choisir_k(df)
    df = kmeans(df, 4)