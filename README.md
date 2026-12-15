# Quels jeux valent vraiment leur prix ?

Projet d'analyse de données sur un catalogue d'environ 200 000 jeux vidéo Steam.
On croise le prix, le temps de jeu sur Steam et la durée HowLongToBeat pour voir
combien coûte une heure de jeu selon le genre, et si les jeux sont finis ou abandonnés.

## Données

Les données viennent du dump JSON public [leinstay/steamdb](https://github.com/leinstay/steamdb),
qui regroupe Steam, SteamSpy, HowLongToBeat, Metacritic, IGDB et d'autres sources.

| Fichier | Jeux | Taille | Version utilisée |
|---|---|---|---|
| `steamdb.min.json.gz` | 203 313 | ~57 Mo | 3 décembre 2026 |

Cette version on la télécharge depuis la [release du dépôt](https://github.com/justsamyyyy/steamdb-data-engineering/releases/tag/data-2026-12-03) :

```bash
gh release download data-2026-12-03 -R justsamyyyy/steamdb-data-engineering -p steamdb.min.json.gz -D data/raw
```

- Description des colonnes : [README de la source](https://github.com/leinstay/steamdb#schema)
- Licence des données : GPL-3.0

## Installation

Python 3.11 ou plus.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Lancer le projet

Depuis la racine du dépôt :

```bash
python3 scripts/preparation.py          # nettoyage, crée data/clean/
cd scripts/methode
python3 main.py                         # ACP, K-means, analyses discriminantes
python3 figures.py                      # graphiques dans figures/rapport/
cd ../..
streamlit run scripts/dashboard_v2.py   # tableau de bord
```

## Structure

```
.
├── data/
│   ├── raw/                  # données brutes (non versionnées)
│   └── clean/                # données nettoyées
├── figures/                  # graphiques générés (non versionnés)
├── scripts/
│   ├── download_data.py      # téléchargement des données brutes
│   ├── preparation.py        # nettoyage des données
│   ├── dashboard_v2.py       # tableau de bord Streamlit
│   └── methode/
│       ├── const.py          # variables des analyses
│       ├── clean_data.py     # chargement, corrélations, genre principal
│       ├── acp.py            # ACP
│       ├── k_means.py        # K-means
│       ├── evaluation.py     # analyses discriminantes, abandon, prix par heure
│       ├── figures.py        # graphiques du rapport
│       └── main.py           # lance toutes les analyses
├── .streamlit/config.toml    # thème du tableau de bord
├── requirements.txt
└── README.md
```
