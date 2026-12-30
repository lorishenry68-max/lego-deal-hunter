import requests

url = "https://www.vinted.fr/catalog?search_text=lego%20speed%20champion&order=newest_first"

response = requests.get(
    url,
    headers={"User-Agent": "Mozilla/5.0"},
    timeout=20
)

html = response.text

print("CODE HTTP :", response.status_code)
print("CONTIENT LEGO :", "lego" in html.lower())
print("CONTIENT SPEED CHAMPIONS :", "speed champion" in html.lower())
print("CONTIENT /items/ :", "/items/" in html)
