# Exploration de la Base SIRENE

La **base SIRENE** (Système Informatique pour le Répertoire des ENtreprises et des Établissements) est gérée par l'INSEE. Elle recense toutes les entreprises et leurs établissements en France.

## Sources de données

- **data.gouv.fr** : https://www.data.gouv.fr/fr/datasets/base-sirene-des-entreprises-et-de-leurs-etablissements-siren-siret/
- **INSEE** : https://www.sirene.fr/sirene/public/static/open-data

## Deux fichiers principaux

| Fichier | Contenu | Taille approximative |
|---------|---------|---------------------|
| `StockUniteLegale` | Unités légales (entreprises, associations) — identifiées par le **SIREN** (9 chiffres) | ~5 Go CSV |
| `StockEtablissement` | Établissements (lieux d'activité) — identifiés par le **SIRET** (14 chiffres = SIREN + NIC) | ~15 Go CSV |

## Structure du projet

```
.
├── README.md
├── 01_download.py          # Téléchargement des données
├── 02_explore_schema.py    # Exploration du schéma et des colonnes
├── 03_statistics.py        # Statistiques descriptives
├── 04_analyse.ipynb        # Notebook d'analyse interactif
└── data/                   # Dossier de données (à créer)
```

## Démarrage rapide

```bash
# 1. Télécharger les données (stocks complets ou échantillons)
python 01_download.py

# 2. Explorer le schéma
python 02_explore_schema.py

# 3. Calculer des statistiques
python 03_statistics.py

# 4. Analyse interactive
jupyter notebook 04_analyse.ipynb
```
