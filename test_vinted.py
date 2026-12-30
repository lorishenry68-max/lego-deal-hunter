import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin

url = "https://www.vinted.fr/catalog?search_text=lego%20speed%20champion&order=newest_first"

response = requests.get(
    url,
    headers={"User-Agent": "Mozilla/5.0"},
    timeout=20
)

soup = BeautifulSoup(response.text, "html.parser")

annonces = []

for bloc in soup.select('[data-testid="grid-item"]'):
    lien = bloc.select_one('a[data-testid$="--overlay-link"]')
    image = bloc.select_one("img")

    if not lien or not image:
        continue

    titre = image.get("alt", "")
    url_annonce = urljoin("https://www.vinted.fr", lien.get("href", ""))

    annonces.append({
        "titre": titre,
        "lien": url_annonce
    })

print("ANNONCES EXTRAITES :", len(annonces))

for annonce in annonces[:10]:
    print("--------------------")
    print("TITRE :", annonce["titre"])
    print("LIEN :", annonce["lien"])
