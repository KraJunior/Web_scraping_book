"""
scrapers/books_scraper.py — Scraping en direct de Books to Scrape.
"""

import os
import pandas as pd

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from webdriver_manager.chrome import ChromeDriverManager


RAW_DATA_DIR = os.path.join(
    os.path.dirname(__file__),
    "..",
    "data",
    "raw"
)


def get_driver() -> webdriver.Chrome:
    """Initialise le navigateur Chrome en mode headless."""

    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")

    service = Service(ChromeDriverManager().install())

    return webdriver.Chrome(
        service=service,
        options=options
    )


def scrape_books(max_pages=51, save_to_disk=True):

    driver = get_driver()

    # Création du DataFrame final
    df_book = pd.DataFrame()

    try:

        # récupération des données sur plusieurs pages
        for index_page in range(1, max_pages + 1):

            url = f"https://books.toscrape.com/catalogue/page-{index_page}.html"

            driver.get(url)

            print("---------------------------------------")
            print("PAGE DEMANDÉE :", index_page)
            print("URL ACTUELLE :", driver.current_url)

            containers = driver.find_elements(By.CSS_SELECTOR,"article.product_pod")

            data_container = []

            print("NOMBRE DE LIVRES :", len(containers))

            # Boucle de récupération des informations
            # disponibles sur chaque container
            for container in containers:

                titre_livre = container.find_element(By.CSS_SELECTOR,"h3 a").get_attribute("title")

                prix = container.find_element(By.CSS_SELECTOR,"p.price_color").text.replace("£", "")

                disponibilite = container.find_element(By.CSS_SELECTOR,"p.instock.availability").text.strip()

                note_produit = container.find_element(By.CSS_SELECTOR,"p.star-rating").get_attribute("class").split()[-1]

                lien = container.find_element(By.CSS_SELECTOR,"h3 a").get_attribute("href")

                dic_livre = {
                    "titre_livre": titre_livre,
                    "prix": prix,
                    "disponibilite": disponibilite,
                    "note_produit": note_produit,
                    "lien": lien
                }

                data_container.append(dic_livre)

            # Boucle de récupération des variables
            # contenues dans chaque page produit
            for livre in data_container:

                driver.get(livre["lien"])

                # Tableau des informations du livre
                table_info = {}

                lignes_table = driver.find_elements(By.CSS_SELECTOR,"table.table.table-striped tr")

                for ligne in lignes_table:

                    titre = ligne.find_element(By.CSS_SELECTOR,"th").text

                    valeur = ligne.find_element(By.CSS_SELECTOR,"td").text

                    table_info[titre] = valeur

                # Nombre de reviews
                nombre_reviews = table_info["Number of reviews"]

                # Description
                try:
                    description = driver.find_element(
                        By.CSS_SELECTOR,"#product_description + p").text
                except:
                    description = "Pas de description"

                # Catégorie
                categorie = driver.find_element(By.CSS_SELECTOR,"ul.breadcrumb li:nth-child(3) a").text

                # Taxe
                tax = table_info["Tax"].replace("£", "")

                # Ajout des informations
                # dans le dictionnaire du livre
                livre["nombre_reviews"] = nombre_reviews
                livre["description"] = description
                livre["categorie"] = categorie
                livre["tax"] = tax

            # Création du DataFrame de la page
            df_container = pd.DataFrame(data_container)

            # Ajout des données de la page
            # au DataFrame final
            df_book = pd.concat([df_book, df_container],ignore_index=True)

        print("---------------------------------------")
        print("SCRAPING TERMINÉ")
        print("NOMBRE TOTAL DE LIVRES :", len(df_book))

    finally:
        driver.quit()

    # Sauvegarde du CSV brut
    if save_to_disk and not df_book.empty:

        os.makedirs(RAW_DATA_DIR,exist_ok=True)

        filepath = os.path.join(RAW_DATA_DIR,"books_raw.csv")

        df_book.to_csv(filepath,index=False)

        print("FICHIER :", filepath)

    return df_book