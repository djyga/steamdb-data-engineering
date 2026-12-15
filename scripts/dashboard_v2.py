import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
import sys
from pathlib import Path
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler

# on reprend les fonctions de scripts/methode pour avoir exactement les memes resultats que l'analyse
sys.path.insert(0, str(Path(__file__).resolve().parent / "methode"))
from const import VARIABLES_KMEANS
from clean_data import genre_principal
from evaluation import profil_achevement
from k_means import kmeans

# tableau de bord streamlit : filtres, carte de l'acp, k-means et classement
# le theme (couleurs, police) est dans .streamlit/config.toml
# on le lance depuis la racine du projet avec : streamlit run scripts/dashboard_v2.py

st.set_page_config(page_title="Steam x HLTB", layout="wide")

# dossier ou sont les donnees nettoyees par preparation.py
CLEAN_DIR = Path(__file__).resolve().parent.parent / "data" / "clean"

#nom des profils avec les accents pour l'affichage
PROFILS = {"abandonne": "abandonné", "fini": "fini", "rejoue": "rejoué"}
#couleur de chaque profil : rouge abandonne, bleu fini, vert rejoue
COULEURS_PROFIL = {"abandonné": "#ef6f6c", "fini": "#66c0f4", "rejoué": "#a4d007"}
GRIS = "#3a4558"

#des jeux connus qu'on ecrit sur le nuage et sur la carte de l'acp pour se reperer
REPERES = ["Baldur's Gate 3", "Stardew Valley", "Valheim", "Balatro", "Hollow Knight"]
REPERES_CARTE = ["Stardew Valley", "Balatro", "A Short Hike", "Valheim", "Dota 2", "PAYDAY 3"]

#une couleur par genre principal (les 7 genres de la discriminante)
COULEURS_GENRES = {"RPG": "#66c0f4", "Action": "#ef6f6c", "Casual": "#a4d007", "Strategy": "#f6d365",
                   "Simulation": "#c58af9", "Adventure": "#4fd1c5", "Racing": "#f0a35e"}

#nom des clusters pour k = 3 et k = 4 d'apres les medianes que kmeans() affiche dans methode/k_means.py
#les couleurs suivent les profils : rouge quand c'est abandonne, bleu quand c'est fini, vert quand c'est rejoue
NOMS_CLUSTERS = {
    3: {0: "fini et bien noté", 1: "abandonné", 2: "petit et rejoué"},
    4: {0: "fini et bien noté", 1: "petit et rejoué", 2: "mal noté", 3: "long et abandonné"},
}
COULEURS_CLUSTERS = {
    3: {"fini et bien noté": "#66c0f4", "abandonné": "#ef6f6c", "petit et rejoué": "#a4d007"},
    4: {"fini et bien noté": "#66c0f4", "petit et rejoué": "#a4d007", "mal noté": "#f0a35e", "long et abandonné": "#ef6f6c"},
}

#ce que veut dire chaque coin de la carte de l'acp, on l'a trouve avec les medianes des jeux de chaque coin
COINS = [(0.01, 0.99, "petits jeux pas chers<br>rejoués et bien notés", "left", "top"),
         (0.99, 0.99, "jeux longs et chers<br>finis et bien notés", "right", "top"),
         (0.01, 0.01, "petits jeux pas chers<br>moins bien notés", "left", "bottom"),
         (0.99, 0.01, "jeux longs<br>abandonnés", "right", "bottom")]
#graduations en heures pour les axes en log
HEURES = [0.1, 1, 10, 100, 1000]

# colonnes qu'on affiche dans le tableau, nom dans le CSV -> nom affiche a l'ecran
COLONNES_TABLEAU = {
    "name": "Jeu", "prix_usd": "Prix ($)", "hltb_main_hours": "Durée HLTB (h)",
    "average_playtime_hours": "Temps joué (h)", "ratio_achevement": "Ratio d'achèvement",
    "profil": "Profil", "prix_par_heure": "Prix par heure ($)", "wilson": "Note (Wilson)",
}
#le format de ces colonnes avec une petite explication quand on passe la souris sur le titre
#c'est le meme pour le tableau de l'onglet explorer et celui des jeux proches dans la fiche
FORMAT_TABLEAU = {
    "Prix ($)": st.column_config.NumberColumn(format="%.2f"),
    "Durée HLTB (h)": st.column_config.NumberColumn(format="%.1f", help="durée de l'histoire principale d'après HowLongToBeat"),
    "Temps joué (h)": st.column_config.NumberColumn(format="%.1f", help="temps de jeu moyen des joueurs Steam"),
    "Ratio d'achèvement": st.column_config.NumberColumn(format="%.2f",
                                                        help="temps joué / durée de l'histoire, 1 = joué juste le temps de l'histoire"),
    "Prix par heure ($)": st.column_config.NumberColumn(format="%.2f", help="prix / durée de l'histoire"),
    "Note (Wilson)": st.column_config.NumberColumn(format="%.2f", help="note des avis entre 0 et 1, corrigée quand le jeu a peu d'avis"),
}

#pour la fiche d'un jeu : on compare chaque chiffre du jeu a tous les autres jeux
COMPARAISONS = {"hltb_main_hours": "durée de l'histoire", "average_playtime_hours": "temps joué",
                "ratio_achevement": "ratio d'achèvement", "prix_usd": "prix", "wilson": "note (Wilson)",
                "steam_reviews_count": "nombre d'avis"}
#les jeux proches se cherchent sur les 4 variables du kmeans deja centrees reduites par preparation.py (colonnes z_)
VARIABLES_PROCHES = ["z_" + v for v in VARIABLES_KMEANS]

# les memes variables que dans methode/const.py pour la matrice de correlation
#et le nom qu'on affiche a la place du nom de la colonne sinon c'est illisible
VARIABLES_CORR = {
    "log_hltb_main_hours": "Durée histoire", "log_hltb_complete_hours": "Durée 100 %",
    "log_average_playtime_hours": "Temps joué", "log_ratio_achevement": "Ratio d'achèvement",
    "log_steam_reviews_count": "Nombre d'avis", "log_steamspy_owners": "Propriétaires",
    "log_steam_recent_count": "Avis récents", "log_prix_usd": "Prix",
    "steam_reviews_percent": "% avis positifs", "steam_recent_percent": "% avis positifs récents",
    "wilson": "Note Wilson", "metacritic_score": "Note presse", "metacritic_user_score": "Note joueurs",
    "achievements": "Succès", "discount_percent": "Remise",
    "log_prix_par_heure": "Prix par heure", "log_prix_par_heure_joue": "Prix par heure jouée",
}


# on charge les donnees une seule fois grace a st.cache_data sinon streamlit relit le csv a chaque clic
# on ajoute lannee de sortie pour le filtre et les heures joues par dollar pour le classement
@st.cache_data
def charger():
    df = pd.read_csv(CLEAN_DIR / "steam_clean.csv")
    df["annee"] = pd.to_datetime(df["release_date"], errors="coerce").dt.year
    df["heures_par_dollar"] = df["average_playtime_hours"] / df["prix_usd"]
    #on prend la fonction profil_achevement de methode/evaluation.py comme ca c'est les meme profils que dans l'analyse
    df["profil"] = df["ratio_achevement"].apply(profil_achevement).map(PROFILS)
    df = genre_principal(df)

    #acp sur les 4 memes variables que le kmeans (duree, ratio d'achevement, prix et note de wilson)
    #comme ca les clusters ont chacun leur zone sur la carte, on garde les 2 premiers axes
    donnees = df[VARIABLES_KMEANS].dropna()
    z = StandardScaler().fit_transform(donnees)
    modele = PCA()
    coords = modele.fit_transform(z)
    df.loc[donnees.index, "axe1"] = coords[:, 0]
    df.loc[donnees.index, "axe2"] = coords[:, 1]

    #tableau des inerties comme dans acp() de methode/acp.py avec en plus la valeur propre
    #les variables sont standardisees donc la somme des valeurs propres fait 4 (une par variable)
    axes = ["axe " + str(i + 1) for i in range(len(VARIABLES_KMEANS))]
    inertie = pd.DataFrame({"axe": axes, "valeur_propre": modele.explained_variance_,
                            "inertie": modele.explained_variance_ratio_ * 100,
                            "cumul": modele.explained_variance_ratio_.cumsum() * 100})
    #correlation entre chaque variable et chaque axe, c'est ce qui dit ce que veut dire un axe
    correlations = pd.DataFrame(index=[VARIABLES_CORR[v] for v in VARIABLES_KMEANS], columns=axes, dtype=float)
    for i in range(len(axes)):
        for j in range(len(VARIABLES_KMEANS)):
            correlations.iloc[j, i] = np.corrcoef(z[:, j], coords[:, i])[0, 1]

    #le kmeans de methode/k_means.py avec k = 3 et k = 4, chaque fois dans une colonne a part pour pouvoir comparer
    for k in [3, 4]:
        df = kmeans(df, k)
        df["cluster_" + str(k)] = df["cluster"].map(NOMS_CLUSTERS[k])
    return df, inertie, correlations


# methode du coude et silhouette pour k de 2 a 8, pareil que choisir_k() dans methode/k_means.py
#la silhouette sur 19 000 jeux c'est long (40 s) donc persist="disk" garde le resultat meme si on relance streamlit
@st.cache_data(persist="disk", show_spinner=False)
def choisir_k():
    z = StandardScaler().fit_transform(df[VARIABLES_KMEANS].dropna())
    lignes = []
    for k in range(2, 9):
        modele = KMeans(n_clusters=k, n_init=10, random_state=42).fit(z)
        lignes.append({"k": k, "inertie": modele.inertia_, "silhouette": silhouette_score(z, modele.labels_)})
    return pd.DataFrame(lignes)


# petite courbe pour choisir k (inertie ou silhouette), le k choisi avec le bouton est en jaune
def courbe_k(tableau_k, mesure, k):
    fig = go.Figure(go.Scatter(x=tableau_k["k"], y=tableau_k[mesure], mode="lines+markers",
                               line=dict(color="#66c0f4"), marker=dict(size=8)))
    choisi = tableau_k[tableau_k["k"] == k]
    fig.add_scatter(x=choisi["k"], y=choisi[mesure], mode="markers",
                    marker=dict(color="#f6d365", size=16, line=dict(color="white", width=2)))
    fig.update_xaxes(title="k", dtick=1)
    fig.update_layout(showlegend=False)
    return fig


# style commun a tous les graphiques : petites marges, pas de quadrillage et pas de barre d'outils plotly
def afficher(fig, hauteur=450):
    fig.update_layout(height=hauteur, margin=dict(l=0, r=0, t=10, b=0), legend=dict(title="", orientation="h", y=1.06))
    fig.update_xaxes(showgrid=False)
    fig.update_yaxes(showgrid=False)
    st.plotly_chart(fig, config={"displayModeBar": False})


# le nuage durée prévue vs temps joué, chaque point a la couleur de son profil
# le gros point c'est le milieu de chaque profil (la mediane) avec son nom
def nuage(choix):
    #on melange les jeux pour qu'une couleur soit pas toujours dessinee par dessus les autres
    points = choix.sample(frac=1, random_state=0)
    #les durees sont arrondies a 0.1 h et hltb met souvent des heures rondes (818 jeux a 1 h pile)
    #du coup les points s'empilent et ca fait des traits, donc on decale un peu chaque point au hasard
    #(0.05 h et 15 % max), c'est juste pour le dessin les vraies valeurs changent pas
    n = len(points)
    np.random.seed(0)
    x = (points["hltb_main_hours"] + np.random.uniform(-0.05, 0.05, n)) * np.random.uniform(0.85, 1.15, n)
    y = (points["average_playtime_hours"] + np.random.uniform(-0.05, 0.05, n)) * np.random.uniform(0.85, 1.15, n)
    fig = go.Figure(go.Scattergl(x=x, y=y, mode="markers",
                                 text=points["name"], hoverinfo="text",
                                 marker=dict(color=points["profil"].map(COULEURS_PROFIL), size=4, opacity=0.45)))
    #en log plotly veut la position des textes en log10
    for profil, couleur in COULEURS_PROFIL.items():
        jeux = choix[choix["profil"] == profil]
        if jeux.empty:
            continue
        x, y = jeux["hltb_main_hours"].median(), jeux["average_playtime_hours"].median()
        fig.add_scatter(x=[x], y=[y], mode="markers", hoverinfo="skip",
                        marker=dict(color=couleur, size=22, line=dict(color="white", width=2)))
        fig.add_annotation(x=np.log10(x), y=np.log10(y), text=f"<b>{profil}</b>", bgcolor=couleur,
                           font=dict(color="#0b1220", size=14), showarrow=False, yshift=26)
    #les jeux connus avec leur nom en dessous sur un fond sombre sinon on le lit pas au milieu des points
    reperes = choix[choix["name"].isin(REPERES)]
    fig.add_scatter(x=reperes["hltb_main_hours"], y=reperes["average_playtime_hours"], mode="markers", hoverinfo="skip",
                    marker=dict(color="white", size=8, line=dict(color="#0b1220", width=1)))
    for nom, x, y in zip(reperes["name"], reperes["hltb_main_hours"], reperes["average_playtime_hours"]):
        fig.add_annotation(x=np.log10(x), y=np.log10(y), text=nom, showarrow=False, yshift=-15,
                           bgcolor="rgba(11, 18, 32, 0.8)", font=dict(color="white", size=12))
    #axes en log avec les heures ecrites en dessous, on coupe a 500 h sinon quelques jeux extremes ecrasent tout
    textes = [str(h) + " h" for h in HEURES]
    fig.update_xaxes(type="log", tickvals=HEURES, ticktext=textes, title="durée de l'histoire (HowLongToBeat)",
                     range=[np.log10(0.08), np.log10(500)])
    fig.update_yaxes(type="log", tickvals=HEURES, ticktext=textes, title="temps vraiment joué en moyenne (Steam)",
                     range=[np.log10(0.08), np.log10(500)])
    fig.update_layout(showlegend=False)
    afficher(fig, 620)


# la carte de l'acp : chaque point est un jeu, deux jeux proches se ressemblent
# en gris tous les jeux, par dessus les jeux choisis en couleur et en blanc quelques jeux connus pour se reperer
#avec tous les genres on met une legende a la place des gros points sinon les 7 noms se marchent dessus au milieu
def carte(points, colonne, couleurs, legende=False):
    fond = df.dropna(subset=["axe1"])
    fig = go.Figure(go.Scattergl(x=fond["axe1"], y=fond["axe2"], mode="markers", hoverinfo="skip",
                                 marker=dict(color=GRIS, size=3, opacity=0.5), showlegend=False))
    #on melange les jeux pour qu'une couleur soit pas toujours dessinee par dessus les autres
    points = points[points[colonne].isin(list(couleurs))].sample(frac=1, random_state=0)
    fig.add_scattergl(x=points["axe1"], y=points["axe2"], mode="markers", text=points["name"], hoverinfo="text",
                      marker=dict(color=points[colonne].map(couleurs), size=4, opacity=0.6), showlegend=False)
    #le gros point c'est le milieu du groupe (la mediane) avec son nom
    for groupe, couleur in couleurs.items():
        jeux = points[points[colonne] == groupe]
        if legende:
            #une trace vide juste pour avoir la couleur et le nom dans la legende
            fig.add_scatter(x=[None], y=[None], mode="markers", name=groupe, marker=dict(color=couleur, size=10))
            continue
        if jeux.empty:
            continue
        x, y = jeux["axe1"].median(), jeux["axe2"].median()
        fig.add_scatter(x=[x], y=[y], mode="markers", hoverinfo="skip",
                        marker=dict(color=couleur, size=22, line=dict(color="white", width=2)))
        fig.add_annotation(x=x, y=y, text=f"<b>{groupe}</b>", bgcolor=couleur, font=dict(color="#0b1220", size=14),
                           showarrow=False, yshift=26)
    reperes = fond[fond["name"].isin(REPERES_CARTE)]
    fig.add_scatter(x=reperes["axe1"], y=reperes["axe2"], mode="markers", hoverinfo="skip", showlegend=False,
                    marker=dict(color="white", size=8, line=dict(color="#0b1220", width=1)))
    for nom, x, y in zip(reperes["name"], reperes["axe1"], reperes["axe2"]):
        fig.add_annotation(x=x, y=y, text=nom, showarrow=False, yshift=-15, bgcolor="rgba(11, 18, 32, 0.8)",
                           font=dict(color="white", size=12))
    for x, y, texte, cote, hauteur in COINS:
        fig.add_annotation(xref="paper", yref="paper", x=x, y=y, text=texte, showarrow=False, align=cote,
                           xanchor=cote, yanchor=hauteur, font=dict(color="#d6dde8", size=15),
                           bgcolor="rgba(11, 18, 32, 0.85)", borderpad=4)
    #un axe de l'acp c'est un melange de plusieurs chiffres, on ecrit tout le melange a la place des chiffres
    fig.update_xaxes(title="plus long, plus cher, et on en joue une plus petite partie", showticklabels=False,
                     zerolinecolor=GRIS, range=[fond["axe1"].quantile(0.005), reperes["axe1"].max() + 0.6])
    fig.update_yaxes(title="mieux noté et plus rejoué", showticklabels=False, zerolinecolor=GRIS,
                     range=[fond["axe2"].quantile(0.003), max(fond["axe2"].quantile(0.997), reperes["axe2"].max()) + 0.5])
    fig.update_layout(showlegend=legende)
    afficher(fig, 650)


# la carte de l'acp pour la fiche d'un jeu : le jeu en jaune et les jeux qui lui ressemblent en bleu
#on zoome autour du jeu sinon les 10 jeux proches sont tous les uns sur les autres
#rayon c'est la distance du 10e jeu proche, sur la carte il est forcement plus pres que ca (on perd 2 axes)
def carte_proches(jeu, proches, rayon):
    fond = df.dropna(subset=["axe1"])
    fig = go.Figure(go.Scattergl(x=fond["axe1"], y=fond["axe2"], mode="markers", hoverinfo="skip",
                                 marker=dict(color=GRIS, size=4, opacity=0.6)))
    #pas de nom ecrit sur les jeux proches sinon ils se marchent dessus, on les voit en passant la souris et dans le tableau
    fig.add_scatter(x=proches["axe1"], y=proches["axe2"], mode="markers", text=proches["name"], hoverinfo="text",
                    marker=dict(color="#66c0f4", size=11, line=dict(color="white", width=1)))
    fig.add_scatter(x=[jeu["axe1"]], y=[jeu["axe2"]], mode="markers", hoverinfo="skip",
                    marker=dict(color="#f6d365", size=18, line=dict(color="white", width=2)))
    fig.add_annotation(x=jeu["axe1"], y=jeu["axe2"], text=f"<b>{jeu['name']}</b>", bgcolor="#f6d365",
                       font=dict(color="#0b1220", size=14), showarrow=False, yshift=24)
    #memes titres d'axes que la carte de l'onglet acp
    fig.update_xaxes(title="plus long, plus cher, et on en joue une plus petite partie", showticklabels=False,
                     zerolinecolor=GRIS, range=[jeu["axe1"] - rayon, jeu["axe1"] + rayon])
    fig.update_yaxes(title="mieux noté et plus rejoué", showticklabels=False, zerolinecolor=GRIS,
                     range=[jeu["axe2"] - rayon, jeu["axe2"] + rayon])
    fig.update_layout(showlegend=False)
    afficher(fig, 520)


df, inertie, correlations = charger()
# on recupere la liste des genres a partir des colonnes genre_ en enlevant le prefixe
GENRES = [c.replace("genre_", "") for c in df.columns if c.startswith("genre_")]

#les 4 filtres sont dans la barre a gauche, ils servent aux onglets explorer, acp et k-means
#la fiche jeu et le classement ont leurs propres choix
st.sidebar.header("Filtres")
genre = st.sidebar.selectbox("Genre", ["Tous"] + GENRES)
prix = st.sidebar.slider("Prix maximum ($)", 0, 100, 100, step=5, help="100 = 100 $ et plus")
duree = st.sidebar.slider("Durée HowLongToBeat (h)", 0, 200, (0, 200), step=5, help="200 = 200 h et plus")
annees = st.sidebar.slider("Année de sortie", 1979, 2026, (1979, 2026))

garde = df["annee"].between(annees[0], annees[1]) & (df["hltb_main_hours"] >= duree[0])
if prix < 100:
    garde = garde & (df["prix_usd"] <= prix)
if duree[1] < 200:
    garde = garde & (df["hltb_main_hours"] <= duree[1])
if genre != "Tous":
    garde = garde & (df["genre_" + genre] == 1)
#on trie par nombre d'avis comme ca le tableau commence par les jeux connus
choix = df[garde].sort_values("steam_reviews_count", ascending=False)
st.sidebar.caption(f"{len(choix)} jeux sur {len(df)}")

st.title("Quels jeux valent vraiment leur prix ?")
onglet_explorer, onglet_acp, onglet_kmeans, onglet_fiche, onglet_classement, onglet_correlations = st.tabs(
    ["Explorer", "ACP", "K-means", "Fiche jeu", "Classement", "Corrélations"])

# ---------------- explorer ----------------
# les 4 chiffres cles, le nuage, les 3 barres des profils et le tableau en dessous
with onglet_explorer:
    if choix.empty:
        st.warning("Aucun jeu ne correspond aux filtres.")
    else:
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("jeux sélectionnés", f"{len(choix):,}".replace(",", " "), border=True)
        c2.metric("durée médiane (HLTB)", f"{choix['hltb_main_hours'].median():.1f} h", border=True)
        c3.metric("prix médian", f"{choix['prix_usd'].median():.2f} $", border=True)
        c4.metric("ratio d'achèvement médian", f"{choix['ratio_achevement'].median():.2f}", border=True)

        st.markdown("**Chaque point est un jeu.** Plus il est à droite, plus son histoire est longue. "
                    "Plus il est haut, plus les joueurs y passent de temps. Les axes vont de 10 en 10 "
                    "(0.1 h, 1 h, 10 h, 100 h) sinon les petits jeux seraient tous écrasés dans le coin.")
        nuage(choix)

        #sur 100 jeux combien sont abandonnes, finis ou rejoues
        #sous chaque barre on ecrit la regle de profil_achevement dans methode/evaluation.py
        st.markdown("**Sur 100 jeux, combien sont abandonnés, finis ou rejoués ?**")
        regles = {"abandonné": "abandonné<br>on joue moins de la moitié de l'histoire",
                  "fini": "fini<br>on joue entre la moitié et 1,5 fois l'histoire",
                  "rejoué": "rejoué<br>on joue plus de 1,5 fois l'histoire"}
        parts = choix["profil"].value_counts(normalize=True).reindex(list(COULEURS_PROFIL), fill_value=0) * 100
        fig = go.Figure(go.Bar(x=list(regles.values()), y=parts, text=parts.round().astype(int).astype(str) + " %",
                               marker_color=list(COULEURS_PROFIL.values()), hoverinfo="skip"))
        fig.update_traces(textposition="outside", textfont_size=18, cliponaxis=False)
        fig.update_yaxes(visible=False, range=[0, parts.max() * 1.25])
        fig.update_layout(bargap=0.35)
        afficher(fig, 330)

        #le tableau des jeux filtres, le premier c'est celui qui a le plus d'avis donc le plus connu
        st.markdown("**La liste des jeux sélectionnés**, du plus connu (le plus d'avis Steam) au moins connu. "
                    "On peut cliquer sur une colonne pour trier.")
        st.dataframe(choix[list(COLONNES_TABLEAU)].rename(columns=COLONNES_TABLEAU), hide_index=True, height=390,
                     column_config=FORMAT_TABLEAU)

# ---------------- acp ----------------
# le tableau des inerties, ce que veut dire chaque axe, puis la carte des jeux coloree par genre
with onglet_acp:
    points = choix.dropna(subset=["axe1"])
    st.markdown("L'ACP résume les 4 chiffres de chaque jeu (durée de l'histoire, ratio d'achèvement, prix et note) "
                "en quelques **axes**. Chaque axe garde une partie de l'information : c'est son **inertie**.")
    gauche, droite = st.columns(2, gap="large")
    with gauche:
        st.markdown("**Inertie de chaque axe**")
        st.dataframe(inertie, hide_index=True, column_config={
            "axe": "axe",
            "valeur_propre": st.column_config.NumberColumn("valeur propre", format="%.2f"),
            "inertie": st.column_config.ProgressColumn("inertie", format="%.1f %%", min_value=0, max_value=100),
            "cumul": st.column_config.ProgressColumn("inertie cumulée", format="%.1f %%", min_value=0, max_value=100),
        })
        st.caption(f"La carte en dessous utilise les axes 1 et 2, elle garde donc {inertie['cumul'][1]:.0f} % "
                   "de l'information. Les axes 3 et 4 ont une valeur propre plus petite que 1, "
                   "ils expliquent moins qu'une seule variable (critère de Kaiser).")
    with droite:
        st.markdown("**Ce que veut dire chaque axe** (corrélation entre la variable et l'axe)")
        #rouge quand la variable monte avec l'axe, bleu quand elle baisse
        st.dataframe(correlations.style.format("{:.2f}").background_gradient(cmap="RdBu_r", vmin=-1, vmax=1))
        st.caption("Axe 1 : plus long, plus cher et on en joue une plus petite partie. "
                   "Axe 2 : mieux noté et plus rejoué.")

    st.markdown("**Chaque point est un jeu. Deux jeux proches se ressemblent.** En gris tous les jeux, "
                "en couleur le genre choisi, en blanc des jeux connus pour se repérer.")
    if points.empty:
        st.warning("Aucun jeu ne correspond aux filtres.")
    else:
        #soit les 7 genres en meme temps soit un seul genre pour mieux voir ou il est
        genre_carte = st.radio("Genre", ["Tous les genres"] + list(COULEURS_GENRES), horizontal=True)
        if genre_carte == "Tous les genres":
            carte(points, "genre_principal", COULEURS_GENRES, legende=True)
        else:
            carte(points, "genre_principal", {genre_carte: COULEURS_GENRES[genre_carte]})

# ---------------- k-means ----------------
# les clusters sur la meme carte que l'acp, leur description et les courbes pour choisir k
with onglet_kmeans:
    points = choix.dropna(subset=["axe1"])
    st.markdown("Le K-means range les jeux en **k groupes** (clusters) de jeux qui se ressemblent sur les mêmes 4 chiffres. "
                "On les montre sur la carte de l'ACP.")
    #on peut comparer k = 3 et k = 4 (4 c'est le k de methode/main.py)
    k = st.radio("Nombre de clusters (k)", [3, 4], index=1, horizontal=True)
    if points.empty:
        st.warning("Aucun jeu ne correspond aux filtres.")
    else:
        colonne = "cluster_" + str(k)
        couleurs = COULEURS_CLUSTERS[k]
        carte(points, colonne, couleurs)

        #les medianes de chaque cluster et la part de chaque profil dedans
        #la case du cluster a la meme couleur que sur la carte
        st.markdown("**Les clusters** : médianes et part de chaque profil (un cluster mélange plusieurs profils)")
        resume = points.groupby(colonne).agg(jeux=("name", "size"), histoire=("hltb_main_hours", "median"),
                                              joue=("average_playtime_hours", "median"), prix=("prix_usd", "median"),
                                              avis=("steam_reviews_percent", "median"))
        resume = resume.join(pd.crosstab(points[colonne], points["profil"], normalize="index") * 100)
        resume = resume.reindex([g for g in couleurs if g in resume.index]).reset_index(names="cluster")
        def couleur_case(nom):
            return "background-color: " + couleurs[nom] + "; color: #0b1220"
        st.dataframe(resume.style.map(couleur_case, subset=["cluster"]),
                     hide_index=True, column_config={
                         "cluster": st.column_config.TextColumn("cluster", width="medium"),
                         "jeux": "nombre de jeux",
                         "histoire": st.column_config.NumberColumn("durée de l'histoire", format="%.1f h"),
                         "joue": st.column_config.NumberColumn("temps joué", format="%.1f h"),
                         "prix": st.column_config.NumberColumn("prix", format="%.2f $"),
                         "avis": st.column_config.NumberColumn("avis positifs", format="%.0f %%"),
                         "abandonné": st.column_config.NumberColumn("% abandonné", format="%.0f %%"),
                         "fini": st.column_config.NumberColumn("% fini", format="%.0f %%"),
                         "rejoué": st.column_config.NumberColumn("% rejoué", format="%.0f %%"),
                     })

    #le choix de k se fait sur tous les jeux, pas sur les jeux filtres
    #a gauche le coude et a droite la silhouette comme dans choisir_k() de methode/k_means.py
    st.markdown("**Choisir k** (sur tous les jeux)")
    with st.spinner("calcul du coude et de la silhouette..."):
        tableau_k = choisir_k()
    gauche, droite = st.columns(2, gap="large")
    with gauche:
        st.markdown("méthode du coude (inertie intra-cluster)")
        afficher(courbe_k(tableau_k, "inertie", k), 260)
    with droite:
        st.markdown("score de silhouette")
        afficher(courbe_k(tableau_k, "silhouette", k), 260)

# ---------------- fiche jeu ----------------
# on choisit un jeu et on voit tout ce qu'on a calcule dessus puis les jeux qui lui ressemblent le plus
with onglet_fiche:
    #les jeux du plus connu au moins connu comme ca les jeux connus sont en haut de la liste
    #quelques jeux ont le meme nom, dans ce cas on prend celui qui a le plus d'avis
    jeux = df.sort_values("steam_reviews_count", ascending=False)
    noms = jeux["name"].drop_duplicates().tolist()
    nom = st.selectbox("Jeu", noms, index=noms.index("Stardew Valley"), help="on peut taper le nom du jeu pour le chercher")
    jeu = jeux[jeux["name"] == nom].iloc[0]

    #l'image du jeu vient directement de steam avec son appid
    gauche, droite = st.columns([1, 2], gap="large")
    gauche.image(f"https://cdn.akamai.steamstatic.com/steam/apps/{int(jeu['steam_appid'])}/header.jpg")
    with droite:
        st.subheader(nom)
        #genre_principal est vide quand le jeu n'a aucun des 7 genres de la discriminante
        genre_jeu = jeu["genre_principal"] if jeu["genre_principal"] else "aucun des 7 genres"
        st.markdown(f"Sorti le **{jeu['release_date']}**. Genre principal : **{genre_jeu}**. "
                    f"Profil : **{jeu['profil']}**. Cluster (k = 4) : **{jeu['cluster_4']}**.")
        st.caption("Genres Steam : " + jeu["genres"].replace("|", ", "))

    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("prix", "gratuit" if jeu["prix_usd"] == 0 else f"{jeu['prix_usd']:.2f} $", border=True)
    c2.metric("durée de l'histoire", f"{jeu['hltb_main_hours']:.1f} h", border=True, help="d'après HowLongToBeat")
    c3.metric("temps joué", f"{jeu['average_playtime_hours']:.1f} h", border=True, help="d'après Steam")
    c4.metric("ratio d'achèvement", f"{jeu['ratio_achevement']:.2f}", border=True,
              help="temps joué / durée de l'histoire, 1 = joué juste le temps de l'histoire")
    c5.metric("avis positifs", f"{jeu['steam_reviews_percent']:.0f} %", border=True,
              help=f"sur {jeu['steam_reviews_count']:,.0f} avis Steam".replace(",", " "))

    #pour chaque chiffre la part des jeux qui ont un chiffre plus petit
    #ex : 90 % sur la duree ca veut dire que l'histoire est plus longue que celle de 90 % des jeux
    st.markdown(f"**Comparé aux {len(df):,} jeux**".replace(",", " ") +
                " : 90 % veut dire que le jeu a un chiffre plus grand que 90 % des jeux. Le trait du milieu c'est la médiane.")
    parts = [(df[colonne] < jeu[colonne]).mean() * 100 for colonne in COMPARAISONS]
    fig = go.Figure(go.Bar(x=parts, y=list(COMPARAISONS.values()), orientation="h", marker_color="#66c0f4",
                           text=[f"{p:.0f} %" for p in parts], hoverinfo="skip"))
    fig.update_traces(textposition="outside", cliponaxis=False)
    fig.add_vline(x=50, line_dash="dot", line_color="#d6dde8")
    fig.update_xaxes(range=[0, 110], visible=False)
    fig.update_yaxes(autorange="reversed")
    afficher(fig, 300)

    #les jeux proches : distance entre le jeu et tous les autres sur les 4 variables du kmeans
    #c'est la meme distance que celle du kmeans, plus elle est petite plus les jeux se ressemblent
    st.markdown("**Les 10 jeux qui lui ressemblent le plus** (même durée, même ratio d'achèvement, même prix et même note)")
    meme_genre = st.checkbox("seulement des jeux du même genre principal", disabled=not jeu["genre_principal"])
    autres = df[df["name"] != nom]
    #la case peut rester cochee quand on passe a un jeu sans genre principal, dans ce cas on l'ignore
    if meme_genre and jeu["genre_principal"]:
        autres = autres[autres["genre_principal"] == jeu["genre_principal"]]
    #la ligne du jeu melange du texte et des chiffres donc on remet ses 4 valeurs en nombres avant de soustraire
    ecarts = autres[VARIABLES_PROCHES] - jeu[VARIABLES_PROCHES].astype(float)
    distance = np.sqrt((ecarts ** 2).sum(axis=1)).nsmallest(10)
    proches = autres.loc[distance.index]

    st.caption("La carte de l'ACP zoomée autour du jeu : en jaune le jeu choisi, en bleu les 10 jeux proches. "
               "La carte n'a que 2 axes sur 4, donc deux jeux proches sur la carte ne sont pas forcément dans la liste.")
    #un peu de marge autour du 10e jeu et au moins 0.5 pour que la carte soit jamais trop zoomee
    carte_proches(jeu, proches, max(distance.max() * 1.2, 0.5))
    st.dataframe(proches[list(COLONNES_TABLEAU)].rename(columns=COLONNES_TABLEAU), hide_index=True,
                 column_config=FORMAT_TABLEAU)

# ---------------- classement ----------------
# on choisit un genre et un budget et on voit les jeux qui donnent le plus d'heures pour le prix
with onglet_classement:
    c1, c2 = st.columns(2, gap="large")
    genre_classement = c1.selectbox("Genre", GENRES, index=GENRES.index("RPG"))
    budget = c2.slider("Budget maximum ($)", 1, 60, 20)
    # on garde les jeux payants du genre, sous le budget avec au moins 20 avis
    # sinon un jeu joue par 3 personnes peut sortir premier puis on prend les 15 meilleurs
    garde = ((df["genre_" + genre_classement] == 1) & (df["prix_usd"] > 0) & (df["prix_usd"] <= budget)
             & (df["steam_reviews_count"] >= 20))
    top = df[garde].nlargest(15, "heures_par_dollar")
    if top.empty:
        st.info("Aucun jeu payant de ce genre sous ce budget.")
    else:
        st.markdown(f"**Top 15 {genre_classement} à moins de {budget} $**, la couleur dit si les joueurs le finissent")
        texte = [f"{h:.1f} h/$  ({j:.0f} h pour {p:.2f} $)" for h, j, p in
                 zip(top["heures_par_dollar"], top["average_playtime_hours"], top["prix_usd"])]
        fig = px.bar(top, x="heures_par_dollar", y="name", orientation="h", text=texte, color="profil",
                     color_discrete_map=COULEURS_PROFIL, category_orders={"profil": list(COULEURS_PROFIL)},
                     labels={"heures_par_dollar": "heures jouées par dollar", "name": ""})
        #avec les couleurs plotly range les barres par profil donc on retrie de la plus grande a la plus petite
        fig.update_layout(yaxis_categoryorder="total ascending")
        fig.update_traces(textposition="outside", cliponaxis=False)
        fig.update_xaxes(range=[0, top["heures_par_dollar"].max() * 1.45])
        afficher(fig, 580)

# ---------------- correlations ----------------
# la matrice de correlation en couleurs avec la valeur dans chaque case
# rouge quand les deux variables augmentent ensemble et bleu quand l'une monte et l'autre baisse
with onglet_correlations:
    corr = df[list(VARIABLES_CORR)].corr().round(2).rename(index=VARIABLES_CORR, columns=VARIABLES_CORR)
    fig = px.imshow(corr, text_auto=True, color_continuous_scale="RdBu_r", zmin=-1, zmax=1)
    afficher(fig, 750)
