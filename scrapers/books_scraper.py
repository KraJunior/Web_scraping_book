"""
scrapers/books_scraper.py — Scraping en direct de Books to Scrape.

Différence clé par rapport à avant : chaque scraping sauvegarde AUTOMATIQUEMENT
un CSV  dans data/raw/. C'est ce fichier, committé sur GitHub, qui sert
de preuve de la collecte — pas seulement le bouton de téléchargement Streamlit.
"""

import os
from datetime import datetime

import pandas as pd
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By
import time

RAW_DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "raw")


def get_driver() -> webdriver.Chrome:
    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    service = Service(ChromeDriverManager().install())
    return webdriver.Chrome(service=service, options=options)


def scrape_books(max_pages: int = 51, save_to_disk: bool = True) -> pd.DataFrame:
    """
    Renvoie un DataFrame BRUT. Colonnes attendues :
    title, price, rating, availability, stock_quantity, category, image_url, product_url

    Si save_to_disk=True (par défaut), sauvegarde aussi un CSV horodaté
    dans data/raw/ — à committer sur GitHub pour tracer la progression.
    """
    driver = get_driver()
    data_container = []

    try:
        base_url = "https://books.toscrape.com/catalogue/page-{}.html"
        for page in range(1, max_pages + 1):
            driver.get(base_url.format(page))

            # TODO — colle ici ta logique d'extraction (celle de ton notebook, V1-V9) :
            containers = driver.find_elements(By.CSS_SELECTOR, 'article.product_pod')

            #Boucle de récupérations des info disponible sur chaque container
            for container in containers :

                # Titre du livre / prix / disponibilité / nombre de reviews / lien produit
                titre_livre = container.find_element(By.CSS_SELECTOR, 'h3 a').get_attribute('title')
                prix = container.find_element(By.CSS_SELECTOR, 'p.price_color').text.replace('£', '')
                disponibilite = container.find_element(By.CSS_SELECTOR, 'p.instock.availability').text.strip()
                note_produit = container.find_element(By.CSS_SELECTOR, 'p.star-rating').get_attribute('class').split()[-1]
                lien_produit = container.find_element(By.CSS_SELECTOR, 'h3 a').get_attribute('href')

                # Création d'un dictionnaire
                dic_livre = {
                    'titre_livre' : titre_livre,
                    'prix' : prix,
                    'disponibilite' : disponibilite,
                    'note_produit' : note_produit,
                    'lien_produit' : lien_produit
                }
                data_container.append(dic_livre)

                # Boucle de récupération des variables contenues dans chaque page
                for livre in data_container :

                #lancement de la page d'un produit
                    driver.get(livre['lien_produit'])

                    # Récuperons le tableau des informations liés à un livre ligne par ligne en
                    # utilisant un dictionnaire
                    table_info = {}

                    lignes_table = driver.find_elements(By.CSS_SELECTOR, 'table.table.table-striped tr')
                    for ligne in lignes_table :
                            titre=ligne.find_element(By.CSS_SELECTOR, 'th').text
                            valeur=ligne.find_element(By.CSS_SELECTOR, 'td').text
                            table_info[titre] = valeur


                    # Nombre de reviews / Description / Type de produit / Taxe
                    nombre_reviews = table_info['Number of reviews']
                    try :
                        description = driver.find_element(By.CSS_SELECTOR, '#product_description + p').text
                    except :
                        description = "Pas de description"
                    categorie = driver.find_element(By.CSS_SELECTOR, 'ul.breadcrumb li:nth-child(3) a').text
                    tax = table_info['tax'].replace('£', '')

                    # Ajout des info dans le data_container
                    livre['nombre_reviews'] = nombre_reviews
                    livre['description'] = description
                    livre['categorie'] = categorie
                    livre['tax'] = tax
                    pass
                
    finally:
        driver.quit()
        # Création du DataFrame
        df = pd.DataFrame(data_container)

    if save_to_disk and not df.empty:
        os.makedirs(RAW_DATA_DIR, exist_ok=True)
        filename = f"books_raw_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        df.to_csv(os.path.join(RAW_DATA_DIR, filename), index=False)

    return df
