import matplotlib.pyplot as plt
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from const import VARIABLES_KMEANS, FIG_DIR, GENRES_CROISEMENT

# On teste k de 2 a 8 pour choisir le nombre de cluster optimal
# Calcule le coude et le score de la silhouette pour choisir le k optimal
#on enregistre la courbe du coude et celle de la silouhaitte 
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
    return liste_k, inerties, silhouettes

# Calcule le kmeans avec le k choisi en argument puis on décrit chaque cluster avec les médianes
#et on regarde les proportions de chaque genre dans chaque cluster
# Retourne la dataFrame avec une nouvelle colonne "cluster"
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
