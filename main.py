
import os
import base64
import json
import requests

CLIENT_ID = os.environ["EBAY_CLIENT_ID"]
CLIENT_SECRET = os.environ["EBAY_CLIENT_SECRET"]
GH_TOKEN = os.environ["GH_TOKEN"]
REPOSITORY = os.environ["GITHUB_REPOSITORY"]
NTFY_TOPIC = os.environ["NTFY_TOPIC"]
API_URL = "https://api.ebay.com/buy/browse/v1/item_summary/search"
MEMORY_URL = f"https://api.github.com/repos/{REPOSITORY}/contents/seen_ids.json"

def get_token():
    credentials = f"{CLIENT_ID}:{CLIENT_SECRET}"
    encoded = base64.b64encode(credentials.encode()).decode()

    response = requests.post(
        "https://api.ebay.com/identity/v1/oauth2/token",
        headers={
            "Authorization": f"Basic {encoded}",
            "Content-Type": "application/x-www-form-urlencoded"
        },
        data={
            "grant_type": "client_credentials",
            "scope": "https://api.ebay.com/oauth/api_scope"
        },
        timeout=30
    )
    if response.status_code != 200:
        print("ERREUR EBAY :", response.status_code)
        print("DETAILS :", response.text)
    response.raise_for_status()
    return response.json()["access_token"]
    
def load_memory():
    headers = {"Authorization": f"Bearer {GH_TOKEN}"}
    response = requests.get(MEMORY_URL, headers=headers, timeout=30)

    response.raise_for_status()
    data = response.json()

    content = base64.b64decode(data["content"]).decode("utf-8")
    return json.loads(content), data["sha"]


def save_memory(seen_ids, sha):
    headers = {
        "Authorization": f"Bearer {GH_TOKEN}",
        "Accept": "application/vnd.github+json"
    }

    content = json.dumps(seen_ids[-5000:], indent=2)
    encoded = base64.b64encode(content.encode()).decode()

    payload = {
        "message": "Mise a jour de la memoire LEGO DEAL HUNTER",
        "content": encoded,
        "sha": sha
    }

    response = requests.put(
        MEMORY_URL,
        headers=headers,
        json=payload,
        timeout=30
    )
    response.raise_for_status()


def load_keywords():
    with open("keywords.txt", "r", encoding="utf-8") as file:
        return [line.strip() for line in file if line.strip()]



def search_lego(token, keyword):
    response = requests.get(
        API_URL,
        headers={
            "Authorization": f"Bearer {token}",
            "X-EBAY-C-MARKETPLACE-ID": "EBAY_FR"
        },
        params={
            "q": keyword,
            "limit": 50,
            "sort": "newlyListed",
            "category_ids": "19006"
        },
        timeout=30
    )

    if response.status_code != 200:
        print("ERREUR RECHERCHE EBAY :", response.status_code)
        print("DETAILS :", response.text)

    response.raise_for_status()
    annonces = response.json().get("itemSummaries", [])

    exclusions = [
        "livre", "book", "dvd", "blu-ray", "vinyl",
        "vinyle", "cd", "playstation", "xbox",
        "nintendo", "jeu vidéo", "video game"
    ]

    annonces_filtrees = []

    for annonce in annonces:
        titre = annonce.get("title", "").lower()

        if not any(mot in titre for mot in exclusions):
            annonces_filtrees.append(annonce)

    return annonces_filtrees


def send_notification(title, message):
    try:
        response = requests.post(
            f"https://ntfy.sh/{NTFY_TOPIC}",
            data=message.encode("utf-8"),
            headers={"Title": title},
            timeout=15
        )

        if response.status_code == 429:
            print("NTFY : limite de notifications atteinte.")
            return

        response.raise_for_status()
        print("Notification envoyée avec succès.")

    except requests.exceptions.RequestException as e:
        print("ERREUR NTFY :", repr(e))
        print("Le programme continue sans notification.")

def envoyer_au_site(annonces):
    url = os.getenv("GOOGLE_APPS_SCRIPT_URL")
    secret = os.getenv("LEGO_WEBHOOK_SECRET")

    if not url or not secret:
        print("Configuration du site manquante.")
        return

    try:
        response = requests.post(
            url,
            json={
                "secret": secret,
                "annonces": annonces
            },
            timeout=30
        )

        response.raise_for_status()
        print("Réponse du site :", response.text)

    except requests.exceptions.RequestException as e:
        print("Erreur d'envoi au site :", repr(e))

def main():
    token = get_token()
    seen_ids, memory_sha = load_memory()
    seen = set(seen_ids)

    search_term = os.environ.get("SEARCH_TERM", "").strip()
    keywords = [search_term] if search_term else load_keywords()
    new_listings = {}

    print(f"Recherche de {len(keywords)} mots-clés...")
   
    erreurs = 0
    for keyword in keywords:
        print(f"\nRecherche : {keyword}")

        try:
            listings = search_lego(token, keyword)

            for item in listings:
                item_id = item.get("itemId")

                if item_id and item_id not in seen:
                    new_listings[item_id] = item

            print(f"{len(listings)} annonces trouvées")

        except requests.RequestException as error:
            erreurs += 1
            print(f"Erreur pour {keyword} : {error}")

    if erreurs == len(keywords):
        raise RuntimeError("Toutes les recherches eBay ont échoué. Mémoire non modifiée.")

    updated_ids = list(seen | set(new_listings.keys()))
    save_memory(updated_ids, memory_sha)

    print("\n========== NOUVELLES ANNONCES ==========")
    print(f"Nouvelles annonces : {len(new_listings)}")

    envoyer_au_site(list(new_listings.values()))
    for item in new_listings.values():
        price = item.get("price", {})

        print("\n----------------------------")
        print(item.get("title", "Sans titre"))
        print("Prix :", price.get("value", "?"), price.get("currency", ""))
        print("Lien :", item.get("itemWebUrl", "Indisponible"))
        send_notification(
            "Nouvelle annonce LEGO",
            f"{item.get('title', 'Sans titre')}\nPrix : {price.get('value', '?')} €\n{item.get('itemWebUrl', '')}"
        )
if __name__ == "__main__":
    main()
