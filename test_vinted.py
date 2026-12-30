import requests
import re

url = "https://www.vinted.fr/catalog?search_text=lego%20speed%20champion&order=newest_first"

response = requests.get(
    url,
    headers={"User-Agent": "Mozilla/5.0"},
    timeout=20
)

html = response.text

position = html.find("/items/")

if position != -1:
    print("EXTRAIT HTML AUTOUR DE LA PREMIÈRE ANNONCE :")
    print(html[position-1000:position+1500])
else:
    print("Aucune annonce trouvée.")
