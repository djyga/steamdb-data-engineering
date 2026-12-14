# Test du seuil d'avis

Mêmes filtres que preparation.py sauf le nombre d'avis minimal, qu'on fait varier. 
Abandon = ratio d'achèvement < 0,5. 

| Seuil (avis) | Jeux gardés | Ratio d'achèvement médian | % abandon | Prix par heure médian | Wilson médian |
|---|---|---|---|---|---|
| 1 | 20 316 | 1,00 | 26,9 | 2,00 | 0,79 |
| 5 | 20 056 | 1,00 | 26,7 | 2,00 | 0,79 |
| 10 (retenu) | 19 548 | 1,00 | 26,2 | 2,00 | 0,80 |
| 25 | 18 305 | 1,00 | 25,7 | 2,00 | 0,81 |
| 50 | 16 967 | 1,00 | 25,8 | 1,99 | 0,82 |
| 100 | 15 238 | 1,00 | 26,1 | 1,96 | 0,83 |
| 200 | 12 921 | 1,00 | 27,0 | 1,90 | 0,84 |
| 500 | 9 300 | 0,95 | 28,4 | 1,81 | 0,86 |
