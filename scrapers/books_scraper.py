"""
scrapers/books_scraper.py — Scraping en direct de Books to Scrape.

Chaque scraping sauvegarde automatiquement un CSV dans data/raw/.
"""

import os
import time
from datetime import datetime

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


def scrape_books(
    max_pages: int = 50,
    save_to_disk: bool = True
) -> pd.DataFrame:
    """
    Scrape Books to Scrape.

    Retourne un DataFrame brut contenant :

    titre_livre
    prix
    disponibilite
    note_produit
    lien
    nombre_reviews
    description
    categorie
    tax

    Si save_to_disk=True, le CSV est automatiquement
    sauvegardé dans data/raw/.
    """

    driver = get_driver()

    data_books = []

    try:

        # --------------------------------------------------
        # 1. PARCOURS DES PAGES
        # --------------------------------------------------

        for index_page in range(1, max_pages + 1):

            url = (
                "https://books.toscrape.com/catalogue/"
                f"page-{index_page}.html"
            )

            driver.get(url)

            print("---------------------------------------")
            print("PAGE DEMANDÉE :", index_page)
            print("URL ACTUELLE :", driver.current_url)

            containers = driver.find_elements(
                By.CSS_SELECTOR,
                "article.product_pod"
            )

            print("NOMBRE DE LIVRES :", len(containers))

            # --------------------------------------------------
            # 2. RÉCUPÉRATION DES INFORMATIONS DE LA PAGE
            # --------------------------------------------------

            for container in containers:

                titre_livre = container.find_element(By.CSS_SELECTOR,"h3 a").get_attribute("title")

                prix = container.find_element(By.CSS_SELECTOR,"p.price_color").text.replace("£", "").strip()

                disponibilite = container.find_element(By.CSS_SELECTOR,"p.instock.availability").text.strip()

                note_produit = container.find_element(By.CSS_SELECTOR,"p.star-rating").get_attribute("class").split()[-1]

                lien = container.find_element(By.CSS_SELECTOR,"h3 a").get_attribute("href")

                # --------------------------------------------------
                # 3. ACCÈS À LA PAGE DU PRODUIT
                # --------------------------------------------------

                driver.get(lien)

                table_info = {}

                lignes_table = driver.find_elements(By.CSS_SELECTOR,"table.table.table-striped tr")

                for ligne in lignes_table:

                    titre = ligne.find_element(By.CSS_SELECTOR,"th").text

                    valeur = ligne.find_element(By.CSS_SELECTOR,"td").text

                    table_info[titre] = valeur

                # --------------------------------------------------
                # 4. INFORMATIONS COMPLÉMENTAIRES
                # --------------------------------------------------

                nombre_reviews = table_info.get("Number of reviews",None)

                tax = table_info.get("Tax",None
)

                if tax is not None:
                    tax = tax.replace("£", "").strip()

                try:
                    description = driver.find_element(By.CSS_SELECTOR,"#product_description + p").text.strip()
                except Exception:
                    description = "Pas de description"

                categorie = driver.find_element(By.CSS_SELECTOR,"ul.breadcrumb li:nth-child(3) a").text.strip()

                # --------------------------------------------------
                # 5. AJOUT DU LIVRE
                # --------------------------------------------------

                livre = {
                    "titre_livre": titre_livre,
                    "prix": prix,
                    "disponibilite": disponibilite,
                    "note_produit": note_produit,
                    "lien": lien,
                    "nombre_reviews": nombre_reviews,
                    "description": description,
                    "categorie": categorie,
                    "tax": tax
                }

                data_books.append(livre)

            # Petite pause entre les pages
            time.sleep(1)

    finally:

        driver.quit()

    # --------------------------------------------------
    # 6. CRÉATION DU DATAFRAME
    # --------------------------------------------------

    df_book = pd.DataFrame(data_books)

    # --------------------------------------------------
    # 7. SAUVEGARDE CSV
    # --------------------------------------------------

    if save_to_disk and not df_book.empty:

        os.makedirs(
            RAW_DATA_DIR,
            exist_ok=True
        )

        filename = (
            f"books_raw_"
            f"{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        )

        filepath = os.path.join(
            RAW_DATA_DIR,
            filename
        )

        df_book.to_csv(
            filepath,
            index=False
        )

        print("---------------------------------------")
        print("SCRAPING TERMINÉ")
        print("NOMBRE TOTAL DE LIVRES :", len(df_book))
        print("FICHIER :", filepath)

    return df_book