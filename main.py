
import os
import base64
import requests

CLIENT_ID = os.environ["EBAY_CLIENT_ID"]
CLIENT_SECRET = os.environ["EBAY_CLIENT_SECRET"]

API_URL = "https://api.ebay.com/buy/browse/v1/item_summary/search"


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
    response.raise_for_status()
    return response.json()["access_token"]


def load_keywords():
    with open("keywords.txt", "r", encoding="utf-8") as file:
        return [
            line.strip()
            for line in file
            if line.strip()
        ]


def search_lego(token, keyword):
    response = requests.get(
        API_URL,
        headers={
            "Authorization": f"Bearer {token}",
            "X-EBAY-C-MARKETPLACE-ID": "EBAY_FR"
        },
        params={
            "q": keyword,
            "limit": 20,
            "sort": "newlyListed"
        },
        timeout=30
    )
    response.raise_for_status()
    return response.json().get("itemSummaries", [])


def main():
    token = get_token()
    keywords = load_keywords()
    found = {}

    print(f"Recherche de {len(keywords)} mots-clés...")

    for keyword in keywords:
        print(f"\nRecherche : {keyword}")

        try:
            listings = search_lego(token, keyword)

            for item in listings:
                item_id = item.get("itemId")

                if item_id:
                    found[item_id] = item

            print(f"{len(listings)} annonces trouvées")

        except requests.RequestException as error:
            print(f"Erreur pour {keyword} : {error}")

    print("\n========== RESULTATS ==========")
    print(f"Annonces uniques trouvées : {len(found)}")

    for item in found.values():
        price = item.get("price", {})
        print("\n----------------------------")
        print(item.get("title", "Sans titre"))
        print(
            "Prix :",
            price.get("value", "?"),
            price.get("currency", "")
        )
        print("Lien :", item.get("itemWebUrl", "Indisponible"))


if __name__ == "__main__":
    main()

