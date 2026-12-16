
import os
import requests
import base64

CLIENT_ID = os.environ["EBAY_CLIENT_ID"]
CLIENT_SECRET = os.environ["EBAY_CLIENT_SECRET"]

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
        }
    )
    response.raise_for_status()
    return response.json()["access_token"]

def search_lego(token):
    response = requests.get(
        "https://api.ebay.com/buy/browse/v1/item_summary/search",
        headers={"Authorization": f"Bearer {token}"},
        params={"q": "LEGO", "limit": 50, "sort": "newlyListed"}
    )
    response.raise_for_status()
    return response.json().get("itemSummaries", [])

if __name__ == "__main__":
    token = get_token()
    listings = search_lego(token)

    print(f"{len(listings)} annonces trouvées")

    for item in listings:
        price = item.get("price", {}).get("value", "?")
        currency = item.get("price", {}).get("currency", "")
        print("--------------------")
        print(item.get("title", "Sans titre"))
        print(f"Prix : {price} {currency}")
        print(item.get("itemWebUrl", "Lien indisponible"))
