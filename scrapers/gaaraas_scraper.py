"""
scrapers/gaaraas_scraper.py — Scraping en direct des annonces auto Gaaraas.
Sauvegarde automatiquement un CSV horodaté dans data/raw/ à chaque exécution.
"""

import os
from datetime import datetime

import pandas as pd
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
import time

RAW_DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "raw")


def get_driver() -> webdriver.Chrome:
    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    service = Service(ChromeDriverManager().install())
    return webdriver.Chrome(service=service, options=options)


def scrape_gaaraas(max_pages: int = 100, save_to_disk: bool = True) -> pd.DataFrame:
    """
    Renvoie un DataFrame BRUT. Colonnes attendues :
    title, brand, model, year, price, mileage_km, fuel_type, transmission,
    location, seller_type, listing_url, image_url

    Si save_to_disk=True, sauvegarde aussi un CSV horodaté dans data/raw/.
    """
    driver = get_driver()
    data_container = []

    try:
        base_url = "https://www.gaaraas.sn/annonces?page={}"  # ajuste selon l'URL réelle
        for page in range(1, max_pages + 1):

            base_url = "https://www.gaaraas.sn/annonces?page={page}
            driver.get(base_url.format(page))

            # TODO :
             # Ouverture de la page
            url = f'https://www.gaaraas.com/fr/users/dakar-auto?page={page}'
            driver.get(url)
            time.sleep(4)
        
            # Affichage dans les log
            print("PAGE DEMANDÉE :", page)
            print("URL ACTUELLE :", driver.current_url)
        
            # Récupération des conteneurs
            containers = driver.find_elements(By.CSS_SELECTOR, 'a.common-ad-card')
        
            #creation de note liste
            data_container = []
        
            # condition pour arrêter la recherche des données au contact d'une page vide
            if len(containers) == 0:
                print(f"Page {page} vide — arrêt automatique (fin réelle du site atteinte)")
                break
        
            print(f"Page {page}/100 — {len(containers)} annonces trouvées")
        
            #Boucle de récupérations des info disponible sur chaque container
            for container in containers:
        
                titre = container.find_element(By.CSS_SELECTOR, 'h4').get_attribute('title')
                elements = titre.split()
            
                # Année, marque et modèle
                if len(elements) >= 3 and elements[0].isdigit():
                    annee = elements[0]
                    marque = elements[1]
                    modele = elements[-1]
                elif len(elements) >= 3:
                    annee = pd.NA
                    marque = elements[0]
                    modele = elements[-1]
                else:
                    annee = pd.NA
                    marque = pd.NA
                    modele = pd.NA
                # Prix
                try:
                    prix = container.find_element(By.CSS_SELECTOR, 'span.price').text
                except:
                    prix = pd.NA
                # Kilométrage
                try:
                    kilometrage = container.find_element(By.CSS_SELECTOR,'div.ad-vehicle-mileage div.value').text.replace('KM', '')
                except:
                    kilometrage = pd.NA
                # Type de boîte de vitesse
                boite_vitesse = container.find_element(By.CSS_SELECTOR, 'div.transmission').text
                # Région de vente
                region_vente = container.find_element(By.CSS_SELECTOR, 'div.location').text
                # Lien de chaque annonce
                lien = container.get_attribute('href')
            
                # Création d'un distionnaire
                dic_annonce = {
                    'marque': marque,
                    'modele': modele,
                    'annee': annee,
                    'prix': prix,
                    'kilometrage': kilometrage,
                    'boite_vitesse':boite_vitesse,
                    'region_vente': region_vente,
                    'lien': lien
                }
            
                # Ajout du dictionnaire dans la liste
                data_container.append(dic_annonce)
        
        
        print(f"\nScraping terminé : {page - 1} pages réelles trouvées, {len(df_gaaraas)} annonces au total")
        pass
    finally:
            driver.quit()
            df = pd.DataFrame(data_container)

    if save_to_disk and not df.empty:
        os.makedirs(RAW_DATA_DIR, exist_ok=True)
        filename = f"gaaraas_raw_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        df.to_csv(os.path.join(RAW_DATA_DIR, filename), index=False)

    return df
