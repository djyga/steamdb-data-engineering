# Valeurs manquantes

On compare le nombre médian d'avis Steam (notre mesure de popularité) entre les jeux où la variable est connue et ceux où elle manque. Les faux zéros ont d'abord été remplacés par des valeurs manquantes. 203 313 jeux au départ.

| Variable | % manquant | Médiane des avis si connue | Médiane des avis si manquante | Type | Ce qu'on en fait |
|---|---|---|---|---|---|
| hltb_main_hours | 85,1 | 215 | 12 | MAR | jeux supprimés (filtre durée HLTB connue) |
| average_playtime_hours | 64,5 | 26 | 14 | MAR | jeux supprimés (filtre temps de jeu connu) |
| steamspy_owners | 53,1 | 24 | 11 | MAR | laissé vide, pas imputé |
| metacritic_score | 95,5 | 787 | 17 | MAR | gardé mais trop incomplet pour l'analyse |
| price_usd | 30,4 | 19 | 33 | MNAR | Free to Play sans prix mis à 0, le reste supprimé (filtre prix connu) |
