import json
import requests
from bs4 import BeautifulSoup
from datetime import datetime
import re
import os


# variables 
taille_echantillon = 360 #mettre None pour toutes les pages
url = []
BASE_URL = "http://127.0.0.1:8082"

response = requests.get(BASE_URL+ "/", timeout=10)
response.raise_for_status()
text = BeautifulSoup(response.text, "html.parser")
trouver_a = text.find_all("a")
trouver_href = [lien.get("href") for lien in trouver_a if lien.get("href") is not None]

for lien in trouver_href:
    url.append(BASE_URL + lien)

# 2) Choisir l'échantillon  (EN DEHORS de la fonction, une seule fois)
if taille_echantillon is None:
    echantillon = url
else:
    echantillon = url[:taille_echantillon]        # découpe la liste : regarde liste[:n]

# 3) Une fonction qui traite UNE page et RENVOIE ses infos
def scraper_page(url):
    response = requests.get(url, timeout=10)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")

    titre = soup.find("title").text
    nom = " ".join(titre.split())       # espaces en trop supprimés
    numero = nom.split()[-1]            # le DERNIER mot de nom
    domaines = soup.find("section").find("p").text.split("intervient sur :")[1].strip().rstrip(".").split(", ")  # liste des domaines
    prestations = []
    for li in soup.find_all("li"):
        morceaux = li.text.split(" — ")     # ["Titre", "Catégorie", "modalité"]
        prestations.append({
        "titre": morceaux[0],
        "categorie": morceaux[1],
        "modalite": morceaux[2]
        })
    balise_zone = soup.find("p", class_="coverage")
    if balise_zone is None:
        zone_intervention = None
    else:
        zone_intervention = balise_zone.text.split("Zone d'intervention :")[1].strip()
    texte_langues = soup.find("h2", string="Langues").find_next("p").text
    langues = re.split(r"\s*[,/&]\s*", texte_langues.strip())
    date_maj = soup.find("footer").find_next('small').text.split("Mise à jour : ")[1].strip()
    source = "S4"
    date_scraping = datetime.now().isoformat()

    return {"url": url, "nom": nom, "numero": numero, "domaines": domaines, "prestations" : prestations, "zone": zone_intervention, "langues": langues, "date_maj": date_maj, "source": source, "date_scraping": date_scraping}

resultats = []
erreurs = []

for u in echantillon:
    try:
        resultats.append(scraper_page(u))
    except Exception as e:
        print(f"Erreur lors du scraping de la page {u}: {e}")
        erreurs.append({"url": u, "erreur": str(e)})

os.makedirs("data/raw", exist_ok=True)

with open("data/raw/s4_pages.json", "w", encoding="utf-8") as f:
    json.dump(resultats, f, ensure_ascii=False, indent=2)

with open("data/raw/s4_erreurs.json", "w", encoding="utf-8") as f:
    json.dump(erreurs, f, ensure_ascii=False, indent=2)

