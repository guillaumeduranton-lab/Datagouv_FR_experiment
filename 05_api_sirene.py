#!/usr/bin/env python3
"""
Exploration de la base SIRENE via l'API INSEE.

L'API SIRENE permet d'interroger le répertoire sans télécharger
les fichiers complets (plusieurs Go).

Prérequis :
1. Créer un compte sur https://api.insee.fr/
2. Créer une application et noter la clé Consumer Key + Consumer Secret
3. Définir les variables d'environnement :
       export INSEE_CONSUMER_KEY="votre_clé"
       export INSEE_CONSUMER_SECRET="votre_secret"

Documentation : https://api.insee.fr/catalogue/site/themes/wso2/subthemes/insee/pages/item-info.jag?name=Sirene&version=V3&provider=insee
"""

import os
import sys
import json
import base64
import requests
from datetime import datetime

# ─── Configuration ─────────────────────────────────────────────────────────────
TOKEN_URL = "https://api.insee.fr/token"
API_BASE = "https://api.insee.fr/entreprises/sirene/V3.11"

CONSUMER_KEY = os.environ.get("INSEE_CONSUMER_KEY", "")
CONSUMER_SECRET = os.environ.get("INSEE_CONSUMER_SECRET", "")


def get_token(consumer_key: str, consumer_secret: str) -> str:
    """Obtient un token OAuth2 depuis l'API INSEE."""
    credentials = base64.b64encode(f"{consumer_key}:{consumer_secret}".encode()).decode()
    response = requests.post(
        TOKEN_URL,
        headers={
            "Authorization": f"Basic {credentials}",
            "Content-Type": "application/x-www-form-urlencoded",
        },
        data="grant_type=client_credentials",
        timeout=10,
    )
    response.raise_for_status()
    token = response.json()["access_token"]
    print(f"Token obtenu (expire dans {response.json().get('expires_in', '?')}s)")
    return token


def api_get(token: str, endpoint: str, params: dict = None) -> dict:
    """Effectue une requête GET sur l'API SIRENE."""
    response = requests.get(
        f"{API_BASE}/{endpoint}",
        headers={"Authorization": f"Bearer {token}", "Accept": "application/json"},
        params=params,
        timeout=15,
    )
    if response.status_code == 404:
        return {"error": "Non trouvé"}
    response.raise_for_status()
    return response.json()


def get_unite_legale(token: str, siren: str) -> dict:
    """Récupère les informations d'une unité légale par SIREN."""
    return api_get(token, f"siren/{siren}")


def get_etablissements(token: str, siren: str) -> dict:
    """Récupère les établissements d'une unité légale."""
    return api_get(token, f"siret", params={"q": f"siren:{siren}", "nombre": 20})


def get_etablissement(token: str, siret: str) -> dict:
    """Récupère les informations d'un établissement par SIRET."""
    return api_get(token, f"siret/{siret}")


def search_by_name(token: str, name: str, limit: int = 10) -> dict:
    """Recherche des entreprises par dénomination."""
    query = f'denominationUniteLegale:"{name}"'
    return api_get(token, "siren", params={"q": query, "nombre": limit})


def search_by_activity(token: str, naf_code: str, postal_code: str = None, limit: int = 10) -> dict:
    """Recherche des établissements actifs par code NAF et code postal."""
    q = f"activitePrincipaleEtablissement:{naf_code} AND etatAdministratifEtablissement:A"
    if postal_code:
        q += f" AND codePostalEtablissement:{postal_code}"
    return api_get(token, "siret", params={"q": q, "nombre": limit})


def display_unite_legale(data: dict):
    """Affiche les informations d'une unité légale de façon lisible."""
    if "error" in data:
        print(f"Erreur : {data['error']}")
        return

    ul = data.get("uniteLegale", {})
    periodes = ul.get("periodesUniteLegale", [{}])
    periode = periodes[0] if periodes else {}

    print(f"\n{'─'*50}")
    print(f"SIREN         : {ul.get('siren', 'N/A')}")
    print(f"Dénomination  : {periode.get('denominationUniteLegale', 'N/A')}")
    nom = ul.get('nomUniteLegale', '')
    prenom = ul.get('prenomUsuelUniteLegale', '')
    if nom:
        print(f"Dirigeant     : {prenom} {nom}".strip())
    print(f"État          : {periode.get('etatAdministratifUniteLegale', 'N/A')}")
    print(f"Catégorie jur.: {periode.get('categorieJuridiqueUniteLegale', 'N/A')}")
    print(f"Activité (APE): {periode.get('activitePrincipaleUniteLegale', 'N/A')}")
    print(f"Catégorie     : {ul.get('categorieEntreprise', 'N/A')}")
    print(f"Création      : {ul.get('dateCreationUniteLegale', 'N/A')}")
    print(f"NIC siège     : {periode.get('nicSiegeUniteLegale', 'N/A')}")
    print(f"Employeur     : {periode.get('caractereEmployeurUniteLegale', 'N/A')}")
    print(f"ESS           : {periode.get('economieSocialeSolidaireUniteLegale', 'N/A')}")
    print(f"Société miss. : {periode.get('societeMissionUniteLegale', 'N/A')}")


def display_etablissements(data: dict):
    """Affiche la liste des établissements."""
    etabs = data.get("etablissements", [])
    total = data.get("header", {}).get("total", len(etabs))
    print(f"\n{total} établissement(s) (affichage des {len(etabs)} premiers) :")

    for e in etabs:
        periodes = e.get("periodesEtablissement", [{}])
        periode = periodes[0] if periodes else {}
        adresse = " ".join(filter(None, [
            e.get("adresseEtablissement", {}).get("numeroVoieEtablissement", ""),
            e.get("adresseEtablissement", {}).get("typeVoieEtablissement", ""),
            e.get("adresseEtablissement", {}).get("libelleVoieEtablissement", ""),
            e.get("adresseEtablissement", {}).get("codePostalEtablissement", ""),
            e.get("adresseEtablissement", {}).get("libelleCommuneEtablissement", ""),
        ]))
        siege = " [SIÈGE]" if e.get("etablissementSiege") else ""
        etat = periode.get("etatAdministratifEtablissement", "?")
        print(f"  {'✓' if etat == 'A' else '✗'} {e['siret']}{siege} — {adresse or 'adresse inconnue'}")


def demo_sans_credentials():
    """Démo du schéma de données sans connexion à l'API."""
    print("=" * 60)
    print("  Démonstration du schéma SIRENE")
    print("  (sans connexion API — données simulées)")
    print("=" * 60)

    exemple_ul = {
        "siren": "552049447",
        "dateCreationUniteLegale": "1937-11-21",
        "categorieEntreprise": "GE",
        "periodesUniteLegale": [{
            "denominationUniteLegale": "SNCF",
            "etatAdministratifUniteLegale": "A",
            "categorieJuridiqueUniteLegale": "5191",
            "activitePrincipaleUniteLegale": "49.10Z",
            "nicSiegeUniteLegale": "00034",
            "caractereEmployeurUniteLegale": "O",
            "economieSocialeSolidaireUniteLegale": "N",
            "societeMissionUniteLegale": "N",
        }]
    }

    print("\nExemple de structure uniteLegale (SNCF) :")
    print(json.dumps(exemple_ul, indent=2, ensure_ascii=False))

    exemple_etab = {
        "siret": "55204944700034",
        "siren": "552049447",
        "nic": "00034",
        "etablissementSiege": True,
        "adresseEtablissement": {
            "numeroVoieEtablissement": "2",
            "typeVoieEtablissement": "PL",
            "libelleVoieEtablissement": "AUX ETOILES",
            "codePostalEtablissement": "93212",
            "libelleCommuneEtablissement": "SAINT DENIS CEDEX",
        },
        "periodesEtablissement": [{
            "etatAdministratifEtablissement": "A",
            "activitePrincipaleEtablissement": "49.10Z",
            "caractereEmployeurEtablissement": "O",
        }]
    }

    print("\nExemple de structure etablissement (SNCF siège) :")
    print(json.dumps(exemple_etab, indent=2, ensure_ascii=False))


def main():
    demo_sans_credentials()

    if not CONSUMER_KEY or not CONSUMER_SECRET:
        print("\n" + "=" * 60)
        print("  Pour utiliser l'API SIRENE :")
        print("=" * 60)
        print("  1. Inscrivez-vous sur https://api.insee.fr/")
        print("  2. Créez une application et récupérez vos clés")
        print("  3. Définissez les variables d'environnement :")
        print("       export INSEE_CONSUMER_KEY='votre_clé'")
        print("       export INSEE_CONSUMER_SECRET='votre_secret'")
        print("  4. Relancez ce script")
        return

    try:
        token = get_token(CONSUMER_KEY, CONSUMER_SECRET)
    except Exception as e:
        print(f"Erreur d'authentification : {e}")
        return

    # ── Exemples de requêtes ──────────────────────────────────────────────────
    print("\n\n=== Recherche par SIREN : SNCF (552049447) ===")
    data = get_unite_legale(token, "552049447")
    display_unite_legale({"uniteLegale": data.get("uniteLegale", {})})

    print("\n\n=== Établissements de la SNCF ===")
    data = get_etablissements(token, "552049447")
    display_etablissements(data)

    print("\n\n=== Recherche par nom : 'Airbus' ===")
    data = search_by_name(token, "Airbus", limit=5)
    for ul in data.get("unitesLegales", []):
        periodes = ul.get("periodesUniteLegale", [{}])
        p = periodes[0] if periodes else {}
        print(f"  {ul.get('siren')} — {p.get('denominationUniteLegale', 'N/A')}")

    print("\n\n=== Restaurants actifs à Paris (75001) ===")
    data = search_by_activity(token, "56.10A", postal_code="75001", limit=5)
    for e in data.get("etablissements", []):
        adr = e.get("adresseEtablissement", {})
        print(f"  {e['siret']} — {adr.get('libelleVoieEtablissement', '')} {adr.get('libelleCommuneEtablissement', '')}")


if __name__ == "__main__":
    main()
