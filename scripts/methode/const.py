from pathlib import Path

# Dossier où sont les données nettoyées et les graphiques
CLEAN_DIR = Path(__file__).resolve().parent.parent.parent / "data" / "clean"
FIG_DIR = Path(__file__).resolve().parent.parent.parent / "figures"

# Variables quantitatives qu'on compare entre elles et pour les étallee,
# on prend la version log sinon les données des GRAND JEU très populaire fausse le resultat des correlations 
VARIABLES =[
    "log_hltb_main_hours", "log_hltb_complete_hours", "log_average_playtime_hours",
    "log_ratio_achevement", "log_steam_reviews_count", "log_steamspy_owners",
    "log_steam_recent_count", "log_prix_usd",
    "steam_reviews_percent", "steam_recent_percent", "wilson",
    "metacritic_score", "metacritic_user_score", "achievements",
    "discount_percent", "log_prix_par_heure", "log_prix_par_heure_joue",
]

# Variable pour l'acp. 
# On enlève celle qui font doublon et celles avec trop de vides ou qui n'apportent rien 
VARIABLES_ACP = [
    "log_hltb_main_hours", "log_average_playtime_hours",
    "log_steam_reviews_count", "log_steam_recent_count",
    "log_prix_usd", "wilson", "steam_recent_percent",
]

# Variable pour le k-means
VARIABLES_KMEANS = ["log_hltb_main_hours", "log_ratio_achevement", "log_prix_usd", "wilson"]

#genres dont on regarde la part dans chaque cluster 
GENRES_CROISEMENT = ["genre_Action", "genre_Adventure", "genre_RPG", "genre_Strategy",
                     "genre_Simulation", "genre_Casual", "genre_Indie", "genre_Free To Play"]

#le 7 genres que la discriminante  doit retrouverdu plus rare au plus fréquent
# Un jeu a souvent plusieurs genres donc on lui donne celui qui est le plus rare ici
GENRES_DISCRIMINANTE = ["Racing", "RPG", "Strategy", "Simulation", "Casual", "Action", "Adventure"]

# Variables pour la discriminante sur engagement, prix, note et popularité(le genre )
VARIABLES_DISCRIMINANTE = ["log_hltb_main_hours", "log_ratio_achevement", "log_prix_usd", "wilson", "log_steam_reviews_count"]
