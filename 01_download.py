#!/usr/bin/env python3
"""
Téléchargement des données SIRENE depuis data.gouv.fr

Fichiers disponibles :
- StockUniteLegale : entreprises identifiées par SIREN (9 chiffres)
- StockEtablissement : établissements identifiés par SIRET (14 chiffres)

Ces fichiers sont mis à jour mensuellement par l'INSEE.
"""

import os
import requests
import hashlib
from pathlib import Path
from datetime import datetime

DATA_DIR = Path("data")
DATA_DIR.mkdir(exist_ok=True)

# URLs des stocks complets (mis à jour mensuellement)
# Source: https://www.data.gouv.fr/fr/datasets/base-sirene-des-entreprises-et-de-leurs-etablissements-siren-siret/
DATASETS = {
    "unites_legales": {
        "url": "https://files.data.gouv.fr/insee-sirene/StockUniteLegale_utf8.zip",
        "description": "Unités légales (SIREN) — toutes les entreprises et associations",
        "filename": "StockUniteLegale_utf8.zip",
    },
    "etablissements": {
        "url": "https://files.data.gouv.fr/insee-sirene/StockEtablissement_utf8.zip",
        "description": "Établissements (SIRET) — tous les lieux d'activité",
        "filename": "StockEtablissement_utf8.zip",
    },
}

# API data.gouv.fr pour récupérer les métadonnées du dataset SIRENE
DATASET_API_URL = "https://www.data.gouv.fr/api/1/datasets/558dae0bc751df04b4b13d6f/"


def get_dataset_metadata():
    """Récupère les métadonnées du dataset SIRENE via l'API data.gouv.fr."""
    print("Récupération des métadonnées du dataset SIRENE...")
    try:
        response = requests.get(DATASET_API_URL, timeout=10)
        response.raise_for_status()
        metadata = response.json()
        print(f"  Titre: {metadata['title']}")
        print(f"  Dernière mise à jour: {metadata.get('last_modified', 'N/A')}")
        print(f"  Organisation: {metadata.get('organization', {}).get('name', 'N/A')}")
        print(f"  Nombre de ressources: {len(metadata.get('resources', []))}")
        return metadata
    except requests.RequestException as e:
        print(f"  Impossible de récupérer les métadonnées: {e}")
        return None


def list_available_resources(metadata):
    """Liste toutes les ressources disponibles dans le dataset."""
    if not metadata:
        return []

    resources = metadata.get("resources", [])
    print(f"\n{len(resources)} ressources disponibles :")
    for r in resources:
        size_mb = r.get("filesize", 0) / (1024 * 1024) if r.get("filesize") else 0
        print(f"  - {r['title']}")
        print(f"    URL: {r['url']}")
        print(f"    Taille: {size_mb:.0f} Mo" if size_mb else "    Taille: inconnue")
        print(f"    Mis à jour: {r.get('last_modified', 'N/A')}")
        print()
    return resources


def download_file(url: str, dest_path: Path, chunk_size: int = 1024 * 1024) -> bool:
    """Télécharge un fichier avec barre de progression."""
    try:
        from tqdm import tqdm
        use_tqdm = True
    except ImportError:
        use_tqdm = False

    print(f"Téléchargement: {url}")
    print(f"Destination: {dest_path}")

    try:
        response = requests.get(url, stream=True, timeout=30)
        response.raise_for_status()

        total_size = int(response.headers.get("content-length", 0))
        downloaded = 0

        with open(dest_path, "wb") as f:
            if use_tqdm and total_size:
                with tqdm(total=total_size, unit="B", unit_scale=True) as pbar:
                    for chunk in response.iter_content(chunk_size=chunk_size):
                        f.write(chunk)
                        pbar.update(len(chunk))
            else:
                for chunk in response.iter_content(chunk_size=chunk_size):
                    f.write(chunk)
                    downloaded += len(chunk)
                    if total_size:
                        pct = downloaded / total_size * 100
                        print(f"\r  {pct:.1f}% ({downloaded // 1024 // 1024} Mo)", end="")

        print(f"\nTéléchargé: {dest_path.stat().st_size / 1024 / 1024:.0f} Mo")
        return True

    except requests.RequestException as e:
        print(f"Erreur de téléchargement: {e}")
        return False


def extract_zip(zip_path: Path, extract_dir: Path):
    """Extrait un fichier ZIP."""
    import zipfile
    print(f"Extraction de {zip_path}...")
    with zipfile.ZipFile(zip_path, "r") as zf:
        for name in zf.namelist():
            print(f"  -> {name}")
        zf.extractall(extract_dir)
    print("Extraction terminée.")


def main():
    print("=" * 60)
    print("Téléchargement des données SIRENE")
    print(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    print("=" * 60)

    # Afficher les métadonnées
    metadata = get_dataset_metadata()
    list_available_resources(metadata)

    print("\nFichiers à télécharger :")
    for name, info in DATASETS.items():
        print(f"  - {name}: {info['description']}")

    print("\nCes fichiers sont volumineux (plusieurs Go).")
    print("Pour commencer, vous pouvez utiliser l'API SIRENE pour des requêtes ciblées.")
    print("Voir: https://api.insee.fr/catalogue/site/themes/wso2/subthemes/insee/pages/item-info.jag?name=Sirene&version=V3&provider=insee")

    choice = input("\nTélécharger les données complètes ? (o/N) ").strip().lower()
    if choice != "o":
        print("Téléchargement annulé.")
        return

    for name, info in DATASETS.items():
        dest = DATA_DIR / info["filename"]
        if dest.exists():
            print(f"\n{dest} existe déjà. Ignorer.")
            continue

        success = download_file(info["url"], dest)
        if success:
            extract_zip(dest, DATA_DIR)

    print("\nDonnées prêtes dans le dossier 'data/'")
    print("Lancez maintenant: python 02_explore_schema.py")


if __name__ == "__main__":
    main()
