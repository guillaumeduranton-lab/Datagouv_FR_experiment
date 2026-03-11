#!/usr/bin/env python3
"""
Statistiques descriptives sur les données SIRENE.

Utilise DuckDB pour traiter les fichiers CSV volumineux
sans les charger entièrement en mémoire.

Usage:
    python 03_statistics.py --file data/StockUniteLegale_utf8.csv
    python 03_statistics.py --file data/StockEtablissement_utf8.csv --nrows 1000000
"""

import argparse
import sys
from pathlib import Path

try:
    import duckdb
except ImportError:
    print("Installez duckdb: pip install duckdb")
    sys.exit(1)


def run_query(con, query: str, title: str = ""):
    if title:
        print(f"\n{'─'*50}")
        print(f"  {title}")
        print(f"{'─'*50}")
    result = con.execute(query).df()
    print(result.to_string(index=False))
    return result


def analyse_unites_legales(filepath: Path, nrows: int = None):
    """Analyse statistique du fichier StockUniteLegale."""
    print(f"\n{'='*60}")
    print("  Analyse — Unités légales (SIREN)")
    print(f"{'='*60}")

    con = duckdb.connect()
    limit = f"LIMIT {nrows}" if nrows else ""

    # Vue de travail
    con.execute(f"""
        CREATE VIEW ul AS
        SELECT * FROM read_csv_auto('{filepath}', header=true)
        {limit}
    """)

    run_query(con, "SELECT COUNT(*) AS total_unites FROM ul", "Nombre total d'unités légales")

    run_query(con, """
        SELECT
            etatAdministratifUniteLegale AS etat,
            COUNT(*) AS nb,
            ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2) AS pct
        FROM ul
        GROUP BY etat
        ORDER BY nb DESC
    """, "Répartition par état administratif (A=Active, C=Cessée)")

    run_query(con, """
        SELECT
            categorieEntreprise AS categorie,
            COUNT(*) AS nb,
            ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2) AS pct
        FROM ul
        GROUP BY categorie
        ORDER BY nb DESC
    """, "Répartition par catégorie d'entreprise")

    run_query(con, """
        SELECT
            LEFT(activitePrincipaleUniteLegale, 2) AS section_naf,
            COUNT(*) AS nb
        FROM ul
        WHERE etatAdministratifUniteLegale = 'A'
        GROUP BY section_naf
        ORDER BY nb DESC
        LIMIT 20
    """, "Top 20 secteurs d'activité (entreprises actives, code NAF 2 chiffres)")

    run_query(con, """
        SELECT
            trancheEffectifsUniteLegale AS tranche,
            COUNT(*) AS nb
        FROM ul
        WHERE etatAdministratifUniteLegale = 'A'
        GROUP BY tranche
        ORDER BY tranche
    """, "Répartition par tranche d'effectifs (entreprises actives)")

    run_query(con, """
        SELECT
            SUBSTR(dateCreationUniteLegale, 1, 4) AS annee,
            COUNT(*) AS nb_creations
        FROM ul
        WHERE dateCreationUniteLegale IS NOT NULL
          AND dateCreationUniteLegale != ''
        GROUP BY annee
        ORDER BY annee DESC
        LIMIT 20
    """, "Créations par année (20 dernières)")

    run_query(con, """
        SELECT
            economieSocialeSolidaireUniteLegale AS ess,
            COUNT(*) AS nb
        FROM ul
        GROUP BY ess
        ORDER BY nb DESC
    """, "Entreprises de l'Économie Sociale et Solidaire (ESS)")

    run_query(con, """
        SELECT
            societeMissionUniteLegale AS societe_mission,
            COUNT(*) AS nb
        FROM ul
        GROUP BY societe_mission
        ORDER BY nb DESC
    """, "Sociétés à mission")

    con.close()


def analyse_etablissements(filepath: Path, nrows: int = None):
    """Analyse statistique du fichier StockEtablissement."""
    print(f"\n{'='*60}")
    print("  Analyse — Établissements (SIRET)")
    print(f"{'='*60}")

    con = duckdb.connect()
    limit = f"LIMIT {nrows}" if nrows else ""

    con.execute(f"""
        CREATE VIEW etab AS
        SELECT * FROM read_csv_auto('{filepath}', header=true)
        {limit}
    """)

    run_query(con, "SELECT COUNT(*) AS total_etablissements FROM etab",
              "Nombre total d'établissements")

    run_query(con, """
        SELECT
            etatAdministratifEtablissement AS etat,
            COUNT(*) AS nb,
            ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2) AS pct
        FROM etab
        GROUP BY etat
        ORDER BY nb DESC
    """, "Répartition par état (A=Actif, F=Fermé)")

    run_query(con, """
        SELECT
            etablissementSiege,
            COUNT(*) AS nb
        FROM etab
        WHERE etatAdministratifEtablissement = 'A'
        GROUP BY etablissementSiege
    """, "Sièges vs établissements secondaires (actifs)")

    run_query(con, """
        SELECT
            codePostalEtablissement AS dept,
            COUNT(*) AS nb_etab
        FROM etab
        WHERE etatAdministratifEtablissement = 'A'
          AND codePostalEtablissement IS NOT NULL
        GROUP BY dept
        ORDER BY nb_etab DESC
        LIMIT 20
    """, "Top 20 codes postaux (établissements actifs)")

    run_query(con, """
        SELECT
            LEFT(activitePrincipaleEtablissement, 2) AS section_naf,
            COUNT(*) AS nb
        FROM etab
        WHERE etatAdministratifEtablissement = 'A'
        GROUP BY section_naf
        ORDER BY nb DESC
        LIMIT 20
    """, "Top 20 secteurs d'activité des établissements actifs")

    run_query(con, """
        SELECT
            caractereEmployeurEtablissement AS employeur,
            COUNT(*) AS nb
        FROM etab
        WHERE etatAdministratifEtablissement = 'A'
        GROUP BY employeur
        ORDER BY nb DESC
    """, "Établissements employeurs")

    con.close()


def main():
    parser = argparse.ArgumentParser(description="Statistiques SIRENE avec DuckDB")
    parser.add_argument("--file", type=Path, help="Fichier CSV à analyser")
    parser.add_argument("--nrows", type=int, default=None,
                        help="Nombre de lignes à traiter (défaut: tout)")
    args = parser.parse_args()

    if not args.file:
        # Chercher automatiquement
        ul_path = Path("data/StockUniteLegale_utf8.csv")
        etab_path = Path("data/StockEtablissement_utf8.csv")

        if ul_path.exists():
            analyse_unites_legales(ul_path, args.nrows)
        if etab_path.exists():
            analyse_etablissements(etab_path, args.nrows)

        if not ul_path.exists() and not etab_path.exists():
            print("[!] Aucun fichier de données trouvé.")
            print("    Téléchargez les données avec: python 01_download.py")
            print("    Ou spécifiez un fichier avec: --file <chemin>")
    else:
        if not args.file.exists():
            print(f"[!] Fichier non trouvé : {args.file}")
            sys.exit(1)

        fname = args.file.name.lower()
        if "unitelegale" in fname:
            analyse_unites_legales(args.file, args.nrows)
        elif "etablissement" in fname:
            analyse_etablissements(args.file, args.nrows)
        else:
            print(f"Type de fichier non reconnu: {args.file.name}")
            print("Attendu: StockUniteLegale_*.csv ou StockEtablissement_*.csv")
            sys.exit(1)


if __name__ == "__main__":
    main()
