"""
Page Gaaraas — 1. scraping en direct
                2. téléchargement brut no-code
                3. dashboard nettoyé depuis SQL
"""

import sys
import os

import pandas as pd
import streamlit as st

sys.path.append(os.path.join(os.path.dirname(__file__), ".."))

from scrapers.gaaraas_scraper import scrape_gaaraas
from database.db import init_db
from database.models import Car


st.set_page_config(
    page_title="Gaaraas",
    page_icon="",
    layout="wide"
)

st.title("Gaaraas — Annonces automobiles")


# ============================================================
# Connexion à la base de données
# ============================================================

engine, Session = init_db()


# ============================================================
# 1. SCRAPING EN DIRECT
# ============================================================

st.header("1. Scraping en direct")

max_pages = st.slider(
    "Nombre de pages à scraper",
    min_value=1,
    max_value=100,
    value=2
)


if st.button("Lancer le scraping", type="primary"):

    with st.spinner("Scraping Gaaraas en cours..."):

        try:

            df_raw = scrape_gaaraas(max_pages=max_pages)

            st.session_state["gaaraas_raw"] = df_raw

            st.success(f"{len(df_raw)} annonces scrapées — "f"sauvegardées dans data/raw/.")

        except Exception as e:

            st.error(f"Erreur pendant le scraping : {e}")


if "gaaraas_raw" in st.session_state:

    st.dataframe(st.session_state["gaaraas_raw"].head(20),width="stretch")


# ============================================================
# 2. TÉLÉCHARGEMENT DES DONNÉES BRUTES NO-CODE'
# ============================================================

st.header("2. Télécharger les données brutes")

nocode_path = os.path.join(
    os.path.dirname(__file__),
    "..",
    "data",
    "raw",
    "nocode",
    "gaaraas_scrape_nocode.csv"
)

if os.path.exists(nocode_path):
    with open(nocode_path, "rb") as f:
        st.download_button("Télécharger le CSV brut",data=f,file_name="gaaraas_scrape_nocode.csv",mime="text/csv",)
else:
    st.error("Le fichier brut du scraping no-code est introuvable.")



# ============================================================
# 3. DASHBOARD DES DONNÉES NETTOYÉES
# ============================================================

st.header("3. Dashboard — données nettoyées")


session = Session()

try:

    rows = session.query(Car).all()

    data = [
        {
            "marque": row.marque,
            "modele": row.modele,
            "annee": row.annee,
            "prix": row.prix,
            "kilometrage": row.kilometrage,
            "boite_vitesse": row.boite_vitesse,
            "region_vente": row.region_vente,
            "lien": row.lien
        }
        for row in rows
    ]

    df_cars = pd.DataFrame(data)

finally:

    session.close()


if df_cars.empty:

    st.warning("Aucune donnée Gaaraas disponible dans la base.")

else:

    # --------------------------------------------------------
    # Indicateurs
    # --------------------------------------------------------

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric( "Nombre de voitures",len(df_cars))

    with col2:
        prix_moyen = df_cars["prix"].mean()

        st.metric("Prix moyen",f"{prix_moyen:,.0f}"
            if pd.notna(prix_moyen)
            else "N/A"
        )

    with col3:
        marques = df_cars["marque"].nunique()

        st.metric("Marques distinctes",marques)


    # --------------------------------------------------------
    # Répartition par marque
    # --------------------------------------------------------

    st.subheader("Répartition des voitures par marque")

    marque_counts = (df_cars["marque"].value_counts().head(10)
    )

    st.bar_chart(marque_counts)


    # --------------------------------------------------------
    # Prix moyen par marque
    # --------------------------------------------------------

    st.subheader("Prix moyen par marque")

    prix_par_marque = (df_cars.groupby("marque")["prix"].mean().sort_values(ascending=False).head(10))

    st.bar_chart(prix_par_marque)


    # --------------------------------------------------------
    # Répartition par boîte de vitesse
    # --------------------------------------------------------

    st.subheader("Répartition par type de boîte de vitesse")

    boite_counts = (df_cars["boite_vitesse"].value_counts())

    st.bar_chart(boite_counts)


    # --------------------------------------------------------
    # Tableau des données
    # --------------------------------------------------------

    st.subheader("Données nettoyées")

    st.dataframe(df_cars,width="stretch")