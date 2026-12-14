# On garde ce fichier pour l'instant et on le supprimera plus tard si besoin

import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path
import numpy as np
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score ,accuracy_score, confusion_matrix
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
from sklearn.model_selection import cross_val_predict, StratifiedKFold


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

#on fait 7 contrastes pour la discriminante du plus rare au plus frequent
# un jeu a souvent plusieurs genres donc on lui donne celui qui est le moin present ici
GENRES_DISCRIMINANTE = ["Racing", "RPG", "Strategy", "Simulation", "Casual", "Action", "Adventure"]

#variables pour la discriminante sur le genre dure engagement prix note et popularite
VARIABLES_DISCRIMINANTE = ["log_hltb_main_hours", "log_ratio_achevement", "log_prix_usd", "wilson", "log_steam_reviews_count"]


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
    #on crer les axes seon le nbr de var 
    noms_axes = []
    for i in range(len(VARIABLES_ACP)):
        noms_axes.append("axe" + str(i + 1))
    inertie = pd.DataFrame({
        "inertie_%": modele.explained_variance_ratio_ * 100,
        "cumul_%": modele.explained_variance_ratio_.cumsum() * 100,
    }, index=noms_axes)
    print(len(donnees), "jeux dans l'acp")
    print(inertie.round(1).to_string())
    #on calcule la correlations entre chaque varriable et chaque axe
    correlations = pd.DataFrame(index=VARIABLES_ACP, columns=noms_axes, dtype=float)
    for i in range(len(noms_axes)):
        for j in range(len(VARIABLES_ACP)):
            correlations.iloc[j, i] = np.corrcoef(z[:, j], coords[:, i])[0, 1]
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

#donne a chaque jeu son genre principal parmi les 7
#on parcourt du plus frequent au plus rare le dernier ecrit gagne
def genre_principal(df):
    df["genre_principal"] = None
    for genre in reversed(GENRES_DISCRIMINANTE):
        df.loc[df["genre_" + genre] == 1, "genre_principal"] = genre
    print(df["genre_principal"].value_counts().to_string())
    return df


#validation croisee en 5 pli on entraine sur 4/5 des jeux et on predit le 1/5 restant 5 fois 
#comme ca chaque jeu est predit par un modele qui ne l'a jamais vu
#on affiche le taux de bonne classification la matrice de confusion et le score du hasard pour comparer
def evaluer(X, y, titre):
    print(titre)
    plis = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    modele = LinearDiscriminantAnalysis()
    prediction = cross_val_predict(modele, X, y, cv=plis)
    taux = accuracy_score(y, prediction) * 100
    print("taux de bonne classification :", round(taux, 1), "%")
    classes = sorted(y.unique())
    matrice = confusion_matrix(y, prediction, labels=classes)
    matrice = pd.DataFrame(matrice, index=classes, columns=classes)
    print(matrice.to_string())

    hasard = y.value_counts(normalize=True).max() * 100
    print("hasard (classe la plus frequente) :", round(hasard, 1), "%")
    return matrice


#discriminante 1 est ce qu'on retrouve le genre avec la dure et lengagement et le prix
def discriminante_genre(df):
    df = genre_principal(df)

    colonnes = VARIABLES_DISCRIMINANTE + ["genre_principal"]
    donnees = df.dropna(subset=colonnes)

    y = donnees["genre_principal"]
    X = donnees[VARIABLES_DISCRIMINANTE]
    return evaluer(X, y, "discriminante sur le genre")


#classe un jeu selon son ratio d'achevement
#moins de 0.5 ca veux dire on joue moins de la moitie de lhistoire entre 0.5 et 1.5 veux fini plus de 1.5 cest rejoue
def profil_achevement(ratio):
    if ratio < 0.5:
        return "abandonne"
    if ratio <= 1.5:
        return "fini"
    return "rejoue"


#discriminante 2 peut on prevoir l'abandon avant lachat
#poue aavoir si on peux devinier avant dacher un jeu si il va etre abondonner ou pas
def discriminante_profil(df):
    df["profil"] = df["ratio_achevement"].apply(profil_achevement)
    print(df["profil"].value_counts().to_string())

    colonnes_genres = []
    for colonne in df.columns:
        if colonne.startswith("genre_") and colonne != "genre_principal":
            colonnes_genres.append(colonne)

    colonnes = ["id", "profil", "log_hltb_main_hours", "log_prix_usd"] + colonnes_genres
    donnees = df[colonnes]

    tags = pd.read_csv(CLEAN_DIR / "steam_tags.csv")
    donnees = pd.merge(donnees, tags, on="id")
    donnees = donnees.dropna()

    y = donnees["profil"]
    X = donnees.drop(columns=["id", "profil"])
    return evaluer(X, y, "discriminante sur le profil d'achevement (avant achat)")

#la partie 5 cest juste pour voir si les joueurs finissent les jeux et lesquels sont abandonne
def abandon_par_genre(df):
    total = len(df)
    abandonnes = len(df[df["profil"] == "abandonne"])
    print("jeux abandonnes :", round(abandonnes / total * 100, 1), "%")

    for genre in GENRES_DISCRIMINANTE:
        #onflitre par jenre pour pour le genre no regarde lequl on ete abondonne
        jeux = df[df["genre_principal"] == genre]
        jeux_abandonnes = jeux[jeux["profil"] == "abandonne"]
        pourcentage = len(jeux_abandonnes) / len(jeux) * 100
        print(genre, round(pourcentage, 1), "% abandonnes")


#est ce que les jeux abandonnes sont moins bien note on fait aussi une comparaison de la note de wilson mediane pour les 3 profils
#jai pris la mediane vu que quand jai fait avec la moyenne javias pas pense au jeu ou il ya des val trop extremes 
def note_par_profil(df):
    for profil in ["abandonne", "fini", "rejoue"]:
        jeux = df[df["profil"] == profil]
        note = jeux["wilson"].median()
        print(profil, ": note wilson", round(note, 2))

#on voie sui les jeu qui coutent cher a une plus grande duree de vie
#on prend juste les jeu payant les autres n'ont pas de prix a compaer 
def prix_et_duree(df):
    payants = df[df["prix_usd"] > 0]
    correlation = payants["log_prix_usd"].corr(payants["log_hltb_main_hours"])
    print("correlation prix / duree :", round(correlation, 2))


#combien coute une heure de jeu pourselon le  genre 
#et on compare les jeu qui sont de petit studio ou independent 
#ofc on garde ue les jeux qui on un prix sion prix par heure cest 0 
def cout_par_heure(df):
    payants = df[df["prix_usd"] > 0]

    for genre in GENRES_DISCRIMINANTE:
        jeux = payants[payants["genre_principal"] == genre]
        cout = jeux["prix_par_heure"].median()
        print(genre, ":", round(cout, 2), "$ par heure")

    indes = payants[payants["genre_Indie"] == 1]
    autres = payants[payants["genre_Indie"] == 0]
    print("independants :", round(indes["prix_par_heure"].median(), 2), "$ par heur")
    print("autres :", round(autres["prix_par_heure"].median(), 2), "$ par heure")


if __name__ == "__main__":
    df = charger()
    print(df.shape)
    #matrice_correlation(df)
    modele, coords, correlations = acp(df)
    graphiques_acp(modele, correlations)
    choisir_k(df)
    df = kmeans(df, 4)
    discriminante_genre(df)
    discriminante_profil(df)
    abandon_par_genre(df)
    note_par_profil(df)
    prix_et_duree(df)
    cout_par_heure(df)