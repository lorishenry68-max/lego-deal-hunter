import requests
import re

url = "https://www.vinted.fr/catalog?search_text=lego%20speed%20champion&order=newest_first"

response = requests.get(
    url,
    headers={"User-Agent": "Mozilla/5.0"},
    timeout=20
)

html = response.text

print("PRIX EN EUROS TROUVÉS :")

prix = re.findall(r'\d+(?:[,.]\d{1,2})?\s?€', html)

prix = list(dict.fromkeys(prix))

for p in prix[:30]:
    print(p)

print("NOMBRE DE PRIX :", len(prix))
