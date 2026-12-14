import pandas as pd
import plotly.express as px
from pathlib import Path
from dash import Dash, html, dcc, dash_table, Input, Output
import dash_bootstrap_components as dbc
from methode.evaluation import profil_achevement

# dossier ou sont les donnees nettoyees par preparation.py
CLEAN_DIR = Path(__file__).resolve().parent.parent / "data" / "clean"

# on charge les donnees une seule fois au lancement
# on ajoute lannee de sortie pour le filtre et les heures joues par dollar pour le classement
df = pd.read_csv(CLEAN_DIR / "steam_clean.csv")
df["annee"] = pd.to_datetime(df["release_date"], errors="coerce").dt.year
df["heures_par_dollar"] = df["average_playtime_hours"] / df["prix_usd"]
#on prend la fonction profil_achevement de exploration comme ca c'est les meme profils que dans l'analyse
df["profil"] = df["ratio_achevement"].apply(profil_achevement)

#couleur de chaque profil : rouge abandonne, bleu fini, vert rejoue
COULEURS_PROFIL = {"abandonne": "#e8664f", "fini": "#66c0f4", "rejoue": "#a4d007"}

# on recupere la liste des genrea partir des colonnes genre_ en enlevant le prefixe
GENRES = [c.replace("genre_", "") for c in df.columns if c.startswith("genre_")]

# colonnes qu'on affiche dans le tableau, nom dans le CSV -> nom affiche a l'ecran
COLONNES_TABLEAU = {
    "name": "Jeu", "prix_usd": "Prix ($)", "hltb_main_hours": "Durée HLTB (h)",
    "average_playtime_hours": "Temps joué (h)", "ratio_achevement": "Ratio d'achèvement",
    "profil": "Profil", "prix_par_heure": "Prix par heure ($)", "wilson": "Note (Wilson)",
}

# les memes variables que dans exploration.py pour la matrice de correlation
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

# couleur principale des graphiques
BLEU = "#66c0f4"

# style du tab
STYLE_TABLEAU = {
    "style_table": {"overflowX": "auto", "borderRadius": "8px"},
    "style_header": {"backgroundColor": "#2a475e", "color": "white", "fontWeight": "600", "border": "none"},
    "style_cell": {"backgroundColor": "#1b2838", "color": "#c7d5e0", "border": "none",
                   "borderBottom": "1px solid #2a475e", "padding": "8px 12px", "textAlign": "left",
                   "fontFamily": "Segoe UI, Arial, sans-serif", "fontSize": "14px"},
    "style_data_conditional": [{"if": {"row_index": "odd"}, "backgroundColor": "#202d3d"}],
}


#le theme le graph pour enlever le fond blanc de base come ca tous les graphiques ont le meme style que la page

def joli(fig):
    fig.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      margin=dict(l=40, r=20, t=50, b=40), font_color="#c7d5e0")
    return fig


# cree une petite carte avec un gros chiffre
# l'id sert au callback pour savoir ou ecrire le chiffre
def tuile(id_chiffre, texte):
    return dbc.Col(html.Div([html.Div(id=id_chiffre, className="chiffre"),
                             html.Div(texte, className="legende")], className="carte"), md=3)


# calcule la matrice de correlation et la dessine en couleurs avec la valeur dans chaque case
# il sont en rouge quand les deux variables augmentent ensembleet  bleu quand l'une monte et l'autre baisse
def graphique_correlation():
    corr = df[list(VARIABLES_CORR)].corr().round(2)
    corr = corr.rename(index=VARIABLES_CORR, columns=VARIABLES_CORR)
    fig = px.imshow(corr, text_auto=True, color_continuous_scale="RdBu_r", zmin=-1, zmax=1,
                    title="Matrice de corrélation")
    fig.update_layout(height=750)
    return joli(fig)


# menu a gauche avec les liens vers des pages
menu = html.Div([
    html.H4("Steam et HLTB"),
    dbc.Nav([
        dbc.NavLink("Explorer", href="/", active="exact"),
        dbc.NavLink("Classement", href="/classement", active="exact"),
        dbc.NavLink("Corrélations", href="/correlations", active="exact"),
    ], vertical=True, pills=True),
], className="menu")

# les 4 filtre sur une meme lignchaque filtre prend
filtres = html.Div(dbc.Row([
    dbc.Col([html.Label("Genre"),
             dcc.Dropdown(id="genre", options=["Tous"] + GENRES, value="Tous", clearable=False)], md=3),
    dbc.Col([html.Label("Prix maximum ($)"),
             dcc.Slider(id="prix", min=0, max=100, step=5, value=100, marks={0: "0", 50: "50", 100: "100+"})], md=3),
    dbc.Col([html.Label("Durée HowLongToBeat (h)"),
             dcc.RangeSlider(id="duree", min=0, max=200, step=5, value=[0, 200], marks={0: "0", 100: "100", 200: "200+"})], md=3),
    dbc.Col([html.Label("Année de sortie"),
             dcc.RangeSlider(id="annees", min=1979, max=2026, step=1, value=[1979, 2026],
                             marks={1979: "1979", 2000: "2000", 2026: "2026"})], md=3),
]), className="carte")

# page Explorer avec les filtres les 4 chiffres cles les 2 graphiques et le tableau en dessous
page_explorer = html.Div([
    html.H2("Explorer les jeux", className="mb-4"),
    filtres,
    dbc.Row([tuile("nb_jeux", "jeux sélectionnés"), tuile("duree_med", "durée médiane (HLTB)"),
             tuile("prix_med", "prix médian"), tuile("ratio_med", "ratio d'achèvement médian")]),
    dbc.Row([
        dbc.Col(html.Div(dcc.Graph(id="nuage"), className="carte"), md=7),
        dbc.Col(html.Div(dcc.Graph(id="histo"), className="carte"), md=5),
    ]),
    html.Div(dash_table.DataTable(id="tableau", page_size=10, sort_action="native",
                                  columns=[{"name": nom, "id": col} for col, nom in COLONNES_TABLEAU.items()], **STYLE_TABLEAU),
             className="carte"),
])

# page Classemen on choisis un genre et un budget et on voit les jeux qui donnent le plus d'heures pour le prix
page_classement = html.Div([
    html.H2("Le plus d'heures de jeu par dollar", className="mb-4"),
    html.Div(dbc.Row([
        dbc.Col([html.Label("Genre"),
                 dcc.Dropdown(id="genre_classement", options=GENRES, value="RPG", clearable=False)], md=6),
        dbc.Col([html.Label("Budget maximum ($)"),
                 dcc.Slider(id="budget", min=1, max=60, step=1, value=20, marks={1: "1", 20: "20", 40: "40", 60: "60"})], md=6),
    ]), className="carte"),
    html.Div(dcc.Graph(id="barres"), className="carte"),
])

# page pour la matrice correlation
page_correlations = html.Div([
    html.H2("Corrélations entre les variables", className="mb-4"),
    html.Div(dcc.Graph(figure=graphique_correlation()), className="carte"),
])

# on cree appli avec bootstrap cest pour gere les ligne les colonnes et le menu
# suppress_callback_exceptions car les elements des pages n'existent pas tous en meme temps
app = Dash(__name__, external_stylesheets=[dbc.themes.BOOTSTRAP], suppress_callback_exceptions=True)
app.title = "Steam x HLt"

# dcc.Location lit l'adresse de la page, le menu reste fixe et seul le contenu a droite change
app.layout = html.Div([dcc.Location(id="url"), menu, html.Div(id="page", className="contenu")])


# affiche la bonne page selon le lien clique dans le menu
@app.callback(Output("page", "children"), Input("url", "pathname"))
def changer_page(chemin):
    if chemin == "/classement":
        return page_classement
    if chemin == "/correlations":
        return page_correlations
    return page_explorer


# des quon touche un filtre on garde que les jeux qui correspondent puis on recalcule le tablea les chiffres et les 2 graphique
# 
@app.callback(
    Output("tableau", "data"), Output("nb_jeux", "children"), Output("duree_med", "children"),
    Output("prix_med", "children"), Output("ratio_med", "children"),
    Output("nuage", "figure"), Output("histo", "figure"),
    Input("genre", "value"), Input("prix", "value"), Input("duree", "value"), Input("annees", "value"),
)
def filtrer(genre, prix, duree, annees):
    garde = df["annee"].between(annees[0], annees[1])
    if prix < 100:
        garde = garde & (df["prix_usd"] <= prix)
    if duree[1] < 200:
        garde = garde & (df["hltb_main_hours"] <= duree[1])
    garde = garde & (df["hltb_main_hours"] >= duree[0])
    if genre != "Tous":
        garde = garde & (df["genre_" + genre] == 1)
    #on trie par nombre d'avis comme ca le tableau commence par les jeux connue
    choix = df[garde].sort_values("steam_reviews_count", ascending=False)

    # nuage de points en log pour homogeniser le tous 
    #et chaque point a la couleur de son profil
    nuage = px.scatter(choix, x="hltb_main_hours", y="average_playtime_hours", hover_name="name",
                       color="profil", color_discrete_map=COULEURS_PROFIL,
                       log_x=True, log_y=True, opacity=0.4,
                       labels={"hltb_main_hours": "durée HowLongToBeat (h)", "average_playtime_hours": "temps joué moyen (h)"},
                       title="Durée prévue vs temps réellement joué")
    # histogramme du ratio en log 0 veut dire que les joueur jouen t autant que la duree de lhistoire
    histo = px.histogram(choix, x="log_ratio_achevement", nbins=60, color_discrete_sequence=[BLEU],
                         labels={"log_ratio_achevement": "log du ratio d'achèvement (0 = jeu fini une fois)"},
                         title="Ratio d'achèvement")

    return (choix[list(COLONNES_TABLEAU)].round(2).to_dict("records"),
            f"{len(choix):,}".replace(",", " "),
            f"{choix['hltb_main_hours'].median():.1f} h",
            f"{choix['prix_usd'].median():.2f} $",
            f"{choix['ratio_achevement'].median():.2f}",
            joli(nuage), joli(histo))


# classement on garde les jeux payants du genre, sous le budget avec au moins 20 avis
# sinon un jeu joue par 3 personnes peut sortir premier puis on prend les 15 meilleurs
@app.callback(Output("barres", "figure"), Input("genre_classement", "value"), Input("budget", "value"))
def classer(genre, budget):
    garde = (df["genre_" + genre] == 1) & (df["prix_usd"] > 0) & (df["prix_usd"] <= budget) & (df["steam_reviews_count"] >= 20)
    top = df[garde].nlargest(15, "heures_par_dollar").sort_values("heures_par_dollar")
    fig = px.bar(top, x="heures_par_dollar", y="name", orientation="h", color_discrete_sequence=[BLEU],
                 hover_data=["prix_usd", "average_playtime_hours"],
                 labels={"heures_par_dollar": "heures jouées par dollar", "name": ""},
                 title=f"Top 15 {genre} à moins de {budget} $")
    fig.update_layout(height=550)
    return joli(fig)


if __name__ == "__main__":
    app.run(debug=True)