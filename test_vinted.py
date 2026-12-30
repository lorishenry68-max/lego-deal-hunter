import requests

url = "https://www.vinted.fr/catalog?search_text=lego%20speed%20champion&order=newest_first"

try:
    response = requests.get(
        url,
        headers={"User-Agent": "Mozilla/5.0"},
        timeout=20
    )

    print("CODE HTTP :", response.status_code)
    print("URL FINALE :", response.url)
    print("TAILLE :", len(response.text))

except requests.RequestException as erreur:
    print("ERREUR :", erreur)
