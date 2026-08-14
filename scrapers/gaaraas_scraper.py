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
    data = []

    try:
        base_url = "https://www.gaaraas.sn/annonces?page={}"  # ajuste selon l'URL réelle
        for page in range(1, max_pages + 1):
            driver.get(base_url.format(page))

            # TODO — colle ici ta logique d'extraction (celle de ton notebook) :
           
            pass
    finally:
        driver.quit()

    df = pd.DataFrame(data)

    if save_to_disk and not df.empty:
        os.makedirs(RAW_DATA_DIR, exist_ok=True)
        filename = f"gaaraas_raw_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        df.to_csv(os.path.join(RAW_DATA_DIR, filename), index=False)

    return df
