# Inventaire des variables

Données : dump leinstay/steamdb du 03/12/2026 (archivé dans la release data-2026-12-03 du dépôt)
On garde 23 variables sur la cinquantaine du fichier (liste COLONNES dans scripts/preparation.py).

% manquant = case vide.
% zéros = valeur 0 dans le fichier. 
Pour les listes, une liste vide compte comme manquante.

| Variable | Ce que c'est | Type | % manquant | % zéros | Ce qu'on en fait |
|---|---|---|---|---|---|
| id | identifiant du jeu | identifiant | 0 | 0 | clé |
| name | nom du jeu | identifiant | 0 | - | affichage |
| steam_appid | identifiant Steam | identifiant | 1,2 | 0 | clé |
| kind | steam ou gog_exclusive | qualitative nominale | 0 | - | on garde seulement steam |
| release_date | date de sortie | date | 28,2 | - | gardée |
| price_usd | prix en centimes de dollar | quantitative continue | 39,1 | 0,1 | passé en dollars, prix vide + Free to Play mis à 0, filtre prix connu |
| discount_percent | promo en cours (%) | quantitative continue | 40,0 | 53,2 | gardée (0 = pas de promo, vrai zéro) |
| genres | genres du jeu | qualitative nominale, plusieurs valeurs | < 0,1 | - | noms unifiés, colonnes 0/1, filtre au moins un genre |
| categories | solo, multi, succès... | qualitative nominale, plusieurs valeurs | < 0,1 | - | colonnes 0/1 |
| tags | tags mis par les joueurs | qualitative nominale, plusieurs valeurs | 65,3 | - | colonnes 0/1 dans steam_tags.csv |
| languages | langues de l'interface | qualitative nominale, plusieurs valeurs | 0,1 | - | colonnes 0/1 |
| achievements | nombre de succès | quantitative discrète | 60,4 | 0 | gardée |
| steam_reviews_percent | % d'avis positifs | quantitative continue | 38,7 | 0 | sert pour Wilson |
| steam_reviews_count | nombre d'avis | quantitative discrète | 38,0 | 0 | filtre >= 10 avis, Wilson, log |
| steam_recent_percent | % d'avis positifs sur 30 jours | quantitative continue | 44,3 | 11,1 | gardée |
| steam_recent_count | nombre d'avis sur 30 jours | quantitative discrète | 44,3 | 0 | log(1+x) |
| steamspy_owners | propriétaires estimés (bas de tranche) | ordinale | 53,1 | 0 | 5 classes, log |
| average_playtime_hours | temps de jeu moyen (h) | quantitative continue | 64,4 | 0,1 | 0 -> manquant, filtre, ratio d'achèvement, log |
| average_playtime_source | d'où vient le temps de jeu | qualitative nominale | 64,4 | - | gardée (biais pour Q4) |
| hltb_main_hours | durée histoire principale HLTB (h) | quantitative continue | 84,9 | 0,2 | 0 -> manquant, filtre, ratio, prix par heure, log |
| hltb_complete_hours | durée 100 % HLTB (h) | quantitative continue | 0 | 84,6 | 0 -> manquant, si < main -> manquant, log |
| metacritic_score | note presse /100 | quantitative discrète | 95,5 | 0 | gardée, standardisée |
| metacritic_user_score | note joueurs /100 | quantitative discrète | 93,8 | 0 | gardée |
