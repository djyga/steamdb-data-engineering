# SteamDB – Data Engineering

Projet de data engineering sur un catalogue d'environ 200 000 jeux vidéo (Steam + GOG) : prix, scores et métadonnées.

## Source des données

Les données viennent du dump JSON public **[leinstay/steamdb](https://github.com/leinstay/steamdb)**
(catalogue [Game Gauntlets](https://gamegauntlets.com), qui fusionne Steam, GOG, SteamSpy, GameFAQs,
Metacritic, IGDB, HowLongToBeat, Wikidata et GameRankings). Il est mis à jour chaque nuit.

| Fichier | Lignes | Taille | Lien (version utilisée : `2026-12-03`) |
|---|---|---|---|
| `steamdb.json` | 203 313 | ~546 Mo | [télécharger](https://github.com/leinstay/steamdb/releases/download/2026-12-03/steamdb.json) |
| `steamdb.min.json` | 203 313 | ~370 Mo | [télécharger](https://github.com/leinstay/steamdb/releases/download/2026-12-03/steamdb.min.json) |
| `steamdb.min.json.gz` | 203 313 | ~57 Mo | [télécharger](https://github.com/leinstay/steamdb/releases/download/2026-12-03/steamdb.min.json.gz) |

- Schéma complet (clés, types, taux de remplissage) : [README de la source](https://github.com/leinstay/steamdb#schema)
- Toutes les versions : [releases](https://github.com/leinstay/steamdb/releases)
- Licence des données source : GPL-3.0

> Le fichier fait plus de 100 Mo, la limite de GitHub. Il n'est donc **pas versionné** ici
> (`data/` est dans le `.gitignore`) : on le télécharge avec le script ci-dessous.

## Récupérer les données

```bash
# version figée utilisée par le projet (2026-12-03), reproductible
python3 scripts/download_data.py

# autre version ou autre fichier
python3 scripts/download_data.py --tag latest --file steamdb.min.json.gz
```

Le fichier est enregistré dans `data/raw/`.

## Structure

```
.
├── data/
│   └── raw/            # données brutes téléchargées (non versionnées)
├── scripts/
│   └── download_data.py
└── README.md
```
