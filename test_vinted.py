import requests
import re

url = "https://www.vinted.fr/catalog?search_text=lego%20speed%20champion&order=newest_first"

response = requests.get(url, headers={
    "User-Agent": "Mozilla/5.0"
}, timeout=20)

html = response.text

liens = re.findall(r'["\']([^"\']*/items/[^"\']*)["\']', html)

liens = list(dict.fromkeys(liens))

print("NOMBRE DE RÉFÉRENCES :", len(liens))

for lien in liens[:10]:
    print(lien[:300])
