#!/usr/bin/env python3
"""
Exploration du schéma des données SIRENE.

Documente toutes les colonnes de chaque fichier :
- StockUniteLegale (SIREN)
- StockEtablissement (SIRET)

Fonctionne sans télécharger les données complètes grâce à
une description intégrée du schéma officiel INSEE.
"""

import pandas as pd
from pathlib import Path

DATA_DIR = Path("data")

# ─── Schéma officiel StockUniteLegale ────────────────────────────────────────
# Source: https://www.sirene.fr/static-resources/doc/description_fichier_StockUniteLegale_utf8.pdf
SCHEMA_UNITE_LEGALE = {
    "siren": "Numéro SIREN (9 chiffres) — identifiant unique de l'unité légale",
    "statutDiffusionUniteLegale": "Statut de diffusion (O=diffusible, P=partiellement, N=non diffusible)",
    "unitePurgeeUniteLegale": "Unité purgée (True/False)",
    "dateCreationUniteLegale": "Date de création de l'unité légale (AAAA-MM-JJ)",
    "sigleUniteLegale": "Sigle de l'unité légale",
    "sexeUniteLegale": "Sexe du dirigeant pour les personnes physiques (F/M)",
    "prenom1UniteLegale": "Premier prénom de la personne physique",
    "prenom2UniteLegale": "Deuxième prénom",
    "prenom3UniteLegale": "Troisième prénom",
    "prenom4UniteLegale": "Quatrième prénom",
    "prenomUsuelUniteLegale": "Prénom usuel",
    "pseudonymeUniteLegale": "Pseudonyme",
    "identifiantAssociationUniteLegale": "Numéro RNA pour les associations",
    "trancheEffectifsUniteLegale": "Tranche d'effectifs salariés (code INSEE)",
    "anneeEffectifsUniteLegale": "Année de validité des effectifs",
    "dateDernierTraitementUniteLegale": "Date du dernier traitement dans le répertoire",
    "nombrePeriodesUniteLegale": "Nombre de périodes dans l'historique",
    "categorieEntreprise": "Catégorie d'entreprise (PME, ETI, GE, etc.)",
    "anneeCategorieEntreprise": "Année de validité de la catégorie",
    # Colonnes historisées (période courante)
    "dateDebut": "Date de début de la période courante",
    "etatAdministratifUniteLegale": "État administratif (A=Active, C=Cessée)",
    "nomUniteLegale": "Nom de naissance pour les personnes physiques",
    "nomUsageUniteLegale": "Nom d'usage",
    "denominationUniteLegale": "Dénomination sociale (personnes morales)",
    "denominationUsuelle1UniteLegale": "Dénomination usuelle 1",
    "denominationUsuelle2UniteLegale": "Dénomination usuelle 2",
    "denominationUsuelle3UniteLegale": "Dénomination usuelle 3",
    "categorieJuridiqueUniteLegale": "Catégorie juridique (code INSEE)",
    "activitePrincipaleUniteLegale": "Activité principale (code APE/NAF)",
    "nomenclatureActivitePrincipaleUniteLegale": "Nomenclature de l'APE (NAFRev2, etc.)",
    "nicSiegeUniteLegale": "NIC du siège (5 chiffres)",
    "economieSocialeSolidaireUniteLegale": "Appartenance à l'ESS (O/N)",
    "societeMissionUniteLegale": "Société à mission (O/N)",
    "caractereEmployeurUniteLegale": "Caractère employeur (O/N)",
}

# ─── Schéma officiel StockEtablissement ───────────────────────────────────────
SCHEMA_ETABLISSEMENT = {
    "siren": "Numéro SIREN (9 chiffres)",
    "nic": "Numéro Interne de Classement (5 chiffres) — complète le SIRET",
    "siret": "Numéro SIRET (14 chiffres = SIREN + NIC)",
    "statutDiffusionEtablissement": "Statut de diffusion",
    "dateCreationEtablissement": "Date de création de l'établissement",
    "trancheEffectifsEtablissement": "Tranche d'effectifs salariés",
    "anneeEffectifsEtablissement": "Année de validité des effectifs",
    "activitePrincipaleRegistreMetiersEtablissement": "APE au Registre des métiers (artisanat)",
    "dateDernierTraitementEtablissement": "Date du dernier traitement",
    "etablissementSiege": "Établissement siège (true/false)",
    "nombrePeriodesEtablissement": "Nombre de périodes dans l'historique",
    # Adresse
    "complementAdresseEtablissement": "Complément d'adresse",
    "numeroVoieEtablissement": "Numéro dans la voie",
    "indiceRepetitionEtablissement": "Indice de répétition (bis, ter…)",
    "typeVoieEtablissement": "Type de voie (RUE, BD, AV…)",
    "libelleVoieEtablissement": "Libellé de la voie",
    "codePostalEtablissement": "Code postal",
    "libelleCommuneEtablissement": "Libellé de la commune",
    "libelleCommuneEtrangerEtablissement": "Libellé commune étrangère",
    "distributionSpecialeEtablissement": "Distribution spéciale (BP, CS…)",
    "codeCommuneEtablissement": "Code commune INSEE",
    "codeCedexEtablissement": "Code CEDEX",
    "libelleCedexEtablissement": "Libellé CEDEX",
    "codePaysEtrangerEtablissement": "Code pays étranger",
    "libellePaysEtrangerEtablissement": "Libellé pays étranger",
    # Adresse 2 (complémentaire)
    "complementAdresse2Etablissement": "Complément d'adresse 2",
    "numeroVoie2Etablissement": "Numéro de voie 2",
    "indiceRepetition2Etablissement": "Indice répétition 2",
    "typeVoie2Etablissement": "Type de voie 2",
    "libelleVoie2Etablissement": "Libellé voie 2",
    "codePostal2Etablissement": "Code postal 2",
    "libelleCommune2Etablissement": "Libellé commune 2",
    "libelleCommuneEtranger2Etablissement": "Libellé commune étrangère 2",
    "distributionSpeciale2Etablissement": "Distribution spéciale 2",
    "codeCommune2Etablissement": "Code commune 2",
    "codeCedex2Etablissement": "Code CEDEX 2",
    "libelleCedex2Etablissement": "Libellé CEDEX 2",
    "codePaysEtranger2Etablissement": "Code pays étranger 2",
    "libellePaysEtranger2Etablissement": "Libellé pays étranger 2",
    # Colonnes historisées
    "dateDebut": "Date de début de la période",
    "etatAdministratifEtablissement": "État (A=Actif, F=Fermé)",
    "enseigne1Etablissement": "Enseigne 1",
    "enseigne2Etablissement": "Enseigne 2",
    "enseigne3Etablissement": "Enseigne 3",
    "denominationUsuellEtablissement": "Dénomination usuelle",
    "activitePrincipaleEtablissement": "Activité principale (code APE/NAF)",
    "nomenclatureActivitePrincipaleEtablissement": "Nomenclature APE",
    "caractereEmployeurEtablissement": "Caractère employeur (O/N)",
}

# ─── Codes des tranches d'effectifs ───────────────────────────────────────────
TRANCHES_EFFECTIFS = {
    "NN": "Non employeur",
    "00": "0 salarié (unité non employeur au 31/12 de l'année de référence)",
    "01": "1 ou 2 salariés",
    "02": "3 à 5 salariés",
    "03": "6 à 9 salariés",
    "11": "10 à 19 salariés",
    "12": "20 à 49 salariés",
    "21": "50 à 99 salariés",
    "22": "100 à 199 salariés",
    "31": "200 à 249 salariés",
    "32": "250 à 499 salariés",
    "41": "500 à 999 salariés",
    "42": "1 000 à 1 999 salariés",
    "51": "2 000 à 4 999 salariés",
    "52": "5 000 à 9 999 salariés",
    "53": "10 000 salariés et plus",
}

# ─── Codes des catégories juridiques (principaux) ─────────────────────────────
CATEGORIES_JURIDIQUES = {
    "1000": "Entrepreneur individuel",
    "2110": "Indivision",
    "2120": "Société créée de fait",
    "3110": "Société en nom collectif",
    "3120": "Société en commandite simple",
    "5191": "Société anonyme à conseil d'administration",
    "5498": "SARL",
    "5499": "Société à responsabilité limitée (SARL)",
    "5540": "Société par actions simplifiée",
    "5542": "Société par actions simplifiée unipersonnelle (SASU)",
    "5599": "SAS",
    "6317": "Association déclarée",
    "6318": "Association déclarée (reconnaissance d'utilité publique)",
    "7361": "Établissement public local à caractère industriel ou commercial",
    "9220": "Établissement public national à caractère administratif",
}


def print_schema(name: str, schema: dict):
    print(f"\n{'='*60}")
    print(f"  {name}")
    print(f"{'='*60}")
    print(f"  {len(schema)} colonnes\n")
    for col, desc in schema.items():
        print(f"  {col:<50} {desc}")


def explore_file(filepath: Path, nrows: int = 10000):
    """Explore un fichier CSV SIRENE et affiche des statistiques de base."""
    if not filepath.exists():
        print(f"\n[!] Fichier non trouvé : {filepath}")
        print("    Lancez d'abord: python 01_download.py")
        return None

    print(f"\nLecture de {filepath} ({nrows} premières lignes)...")
    df = pd.read_csv(filepath, nrows=nrows, low_memory=False, dtype=str)

    print(f"\nDimensions : {df.shape[0]:,} lignes × {df.shape[1]} colonnes")
    print(f"\nColonnes : {list(df.columns)}")

    print("\nValeurs manquantes (%) :")
    missing = (df.isnull().sum() / len(df) * 100).sort_values(ascending=False)
    print(missing[missing > 0].head(20).to_string())

    print("\nAperçu (5 premières lignes) :")
    print(df.head(5).to_string())

    return df


def main():
    print("=" * 60)
    print("  Schéma de la base SIRENE")
    print("=" * 60)

    print_schema("StockUniteLegale — Unités légales (SIREN)", SCHEMA_UNITE_LEGALE)
    print_schema("StockEtablissement — Établissements (SIRET)", SCHEMA_ETABLISSEMENT)

    print(f"\n\n{'='*60}")
    print("  Codes des tranches d'effectifs")
    print(f"{'='*60}")
    for code, label in TRANCHES_EFFECTIFS.items():
        print(f"  {code}  {label}")

    print(f"\n\n{'='*60}")
    print("  Principales catégories juridiques")
    print(f"{'='*60}")
    for code, label in CATEGORIES_JURIDIQUES.items():
        print(f"  {code}  {label}")

    # Exploration des fichiers si disponibles
    print(f"\n\n{'='*60}")
    print("  Exploration des fichiers locaux")
    print(f"{'='*60}")

    for filename in ["StockUniteLegale_utf8.csv", "StockEtablissement_utf8.csv"]:
        filepath = DATA_DIR / filename
        explore_file(filepath)


if __name__ == "__main__":
    main()
