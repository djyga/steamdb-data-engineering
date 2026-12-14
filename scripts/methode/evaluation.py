import pandas as pd
from sklearn.metrics import accuracy_score, confusion_matrix
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
from sklearn.model_selection import cross_val_predict, StratifiedKFold
from const import GENRES_DISCRIMINANTE, VARIABLES_DISCRIMINANTE, CLEAN_DIR
from clean_data import genre_principal

# Validation croisé en 5 plis on entraine sur 4/5 des jeux et on prédit le reste. On le fait 5 fois 
# On affiche le taux de bonne classification la matrice de confusion et le score du hasard pour comparer
# Retourne la matrice de confusion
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


# Discriminante 1 est ce qu'on retrouve le genre avec la durée, l'engagement et le prix
def discriminante_genre(df):
    df = genre_principal(df)

    colonnes = VARIABLES_DISCRIMINANTE + ["genre_principal"]
    donnees = df.dropna(subset=colonnes)

    y = donnees["genre_principal"]
    X = donnees[VARIABLES_DISCRIMINANTE]
    return evaluer(X, y, "discriminante sur le genre")


# Classe un jeu selon son ratio d'achèvement
# Retourne "abandonne" si le ration est inférieur à 0.5, "fini" si ration est entre 0.5 et 1.5, sinon "rejoue"
def profil_achevement(ratio):
    if ratio < 0.5:
        return "abandonne"
    if ratio <= 1.5:
        return "fini"
    return "rejoue"


# Discriminante 2 peut on prévoir l'abandon avant l'achat
# Pour savoir si on peux deviner avant d'acheter un jeu si il va être abandonner ou pas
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

# Calcule les taux d'abandons par genre et affiche le résultat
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

# Détermine si les jeux abandonnés sont moins bien noté et affiche le résultat
def note_par_profil(df):
    for profil in ["abandonne", "fini", "rejoue"]:
        jeux = df[df["profil"] == profil]
        note = jeux["wilson"].median()
        print(profil, ": note wilson", round(note, 2))

# Détermine la corrélation entre le prix et la durée et affiche le résultat
def prix_et_duree(df):
    payants = df[df["prix_usd"] > 0]
    correlation = payants["log_prix_usd"].corr(payants["log_hltb_main_hours"])
    print("correlation prix / duree :", round(correlation, 2))

# Calcule le cout d'une heure de jeu par genre
# Et on compare les jeu qui sont de petit studio ou independent 
# On ignore les jeux gratuits
# Affiche le ratio pour les jeux independants et les autres jeux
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
