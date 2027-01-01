import os
import json
import requests
import base64
from urllib.parse import urlparse
from profit import calculate_profit, check_deal
import re

def detecter_numero_set(titre):
    numeros = re.findall(r"\b\d{4,5}(?:-\d)?\b", titre)
    return numeros[0] if numeros else None
    
GH_TOKEN = os.environ["GH_TOKEN"]
REPOSITORY = os.environ["GITHUB_REPOSITORY"]
GOOGLE_APPS_SCRIPT_URL = os.environ["GOOGLE_APPS_SCRIPT_URL"]
LEGO_WEBHOOK_SECRET = os.environ["LEGO_WEBHOOK_SECRET"]

FICHIER = "vinted_annonces.json"
MEMOIRE = "vinted_seen_ids.json"

API = f"https://api.github.com/repos/{REPOSITORY}/contents/"
HEADERS = {
    "Authorization": f"Bearer {GH_TOKEN}",
    "Accept": "application/vnd.github+json"
}


def lire_fichier(nom):
    response = requests.get(API + nom, headers=HEADERS, timeout=20)

    if response.status_code == 404:
        return {}, None

    response.raise_for_status()
    fichier = response.json()

    contenu = base64.b64decode(fichier["content"])
    return json.loads(contenu), fichier["sha"]


def lire_annonces():
    donnees, _ = lire_fichier(FICHIER)
    return donnees.get("annonces", [])


def sauvegarder_memoire(ids, sha):
    contenu = json.dumps(
        {"annonces": sorted(ids)},
        ensure_ascii=False,
        indent=2
    )

    donnees = {
        "message": "Mise à jour mémoire Vinted",
        "content": base64.b64encode(contenu.encode()).decode()
    }

    if sha:
        donnees["sha"] = sha

    response = requests.put(
        API + MEMOIRE,
        headers=HEADERS,
        json=donnees,
        timeout=20
    )
    response.raise_for_status()


def envoyer_au_site(annonces):
    memoire, sha = lire_fichier(MEMOIRE)
    deja_vues = set(memoire.get("annonces", []))

    nouvelles = []

    for annonce in annonces:
        lien = annonce.get("lien", "").strip()
        chemin = urlparse(lien).path

        # On ignore les liens de test ou les liens non directs.
        if not chemin.startswith("/items/"):
            continue

        if lien not in deja_vues:
            nouvelles.append(annonce)

    if not nouvelles:
        print("Aucune nouvelle annonce Vinted.")
        return

    annonces_formatees = []

        for annonce in nouvelles:
        titre = annonce.get("titre", "Sans titre")
        numero_set = detecter_numero_set(titre)

        annonces_formatees.append({
            "title": titre,
            "lien": annonce["lien"],
            "numero_set": numero_set,
            "price": {
                "value": annonce.get("prix", "")
            }
        })

    response = requests.post(
        GOOGLE_APPS_SCRIPT_URL,
        json={
            "secret": LEGO_WEBHOOK_SECRET,
            "annonces": annonces_formatees
        },
        timeout=30
    )

    response.raise_for_status()

    # On mémorise uniquement après un envoi réussi.
    deja_vues.update(a["lien"] for a in nouvelles)
    sauvegarder_memoire(deja_vues, sha)

    print("Nouvelles annonces envoyées :", len(nouvelles))


if __name__ == "__main__":
    annonces = lire_annonces()
    envoyer_au_site(annonces)
