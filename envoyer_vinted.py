import os
import json
import requests
import base64

GH_TOKEN = os.environ["GH_TOKEN"]
REPOSITORY = os.environ["GITHUB_REPOSITORY"]
GOOGLE_APPS_SCRIPT_URL = os.environ["GOOGLE_APPS_SCRIPT_URL"]
LEGO_WEBHOOK_SECRET = os.environ["LEGO_WEBHOOK_SECRET"]

FICHIER = "vinted_annonces.json"

def lire_annonces():
    url = f"https://api.github.com/repos/{REPOSITORY}/contents/{FICHIER}"

    response = requests.get(
        url,
        headers={"Authorization": f"Bearer {GH_TOKEN}"},
        timeout=20
    )
    response.raise_for_status()

    contenu = base64.b64decode(response.json()["content"])
    donnees = json.loads(contenu)

    return donnees.get("annonces", [])

def envoyer_au_site(annonces):
    annonces_formatees = []

    for annonce in annonces:
        annonces_formatees.append({
            "title": annonce.get("titre", "Sans titre"),
            "lien": annonce.get("lien", ""),
            "price": {
                "value": annonce.get("prix", "")
            }
        })

    if not annonces_formatees:
        print("Aucune annonce Vinted à envoyer.")
        return

    response = requests.post(
        GOOGLE_APPS_SCRIPT_URL,
        json={
            "secret": LEGO_WEBHOOK_SECRET,
            "annonces": annonces_formatees
        },
        timeout=30
    )

    response.raise_for_status()
    print("Annonces Vinted envoyées :", len(annonces_formatees))

if __name__ == "__main__":
    annonces = lire_annonces()
    envoyer_au_site(annonces)
