"""
Page Books — 1. scraping en direct  2. téléchargement brut  3. dashboard nettoyé
"""

import sys
import os
from datetime import datetime

import pandas as pd
import streamlit as st

sys.path.append(os.path.join(os.path.dirname(__file__), ".."))

from scrapers.books_scraper import scrape_books
from database.db import init_db
from database.models import Book

st.set_page_config(page_title="Books", page_icon="", layout="wide")
st.title("Books to Scrape")

engine, Session = init_db()

# ── 1. Scraping en direct ────────────────────────────────────────────────
st.header("1. Scraping en direct")
max_pages = st.slider("Nombre de pages à scraper", min_value=1, max_value=50, value=5)

if st.button("Lancer le scraping", type="primary"):
    with st.spinner("Scraping en cours..."):
        try:
            df_raw = scrape_books(max_pages=max_pages)  # sauvegarde aussi dans data/raw/
            st.session_state["books_raw"] = df_raw
            st.success(f"{len(df_raw)} livres scrapés — sauvegardés dans data/raw/.")
        except Exception as e:
            st.error(f"Erreur pendant le scraping : {e}")

if "books_raw" in st.session_state:
    st.dataframe(st.session_state["books_raw"].head(20), use_container_width=True)

# ── 2. Téléchargement des données brutes ─────────────────────────────────
st.header("2. Télécharger les données brutes")

nocode_path = os.path.join(
    os.path.dirname(__file__),
    "..",
    "data",
    "raw",
    "nocode",
    "book_scrape_nocode.csv"
)

if os.path.exists(nocode_path):
    with open(nocode_path, "rb") as f:
        st.download_button(
            "Télécharger le CSV brut",
            data=f,
            file_name="book_scrape_nocode.csv",
            mime="text/csv",
        )
else:
    st.error("Le fichier brut du scraping no-code est introuvable.")

# ── 3. Dashboard des données nettoyées (depuis la base) ──────────────────
st.header("3. Dashboard — données nettoyées")
session = Session()
rows = session.query(Book).all()
session.close()

if rows:
    df_clean = pd.DataFrame([{
        "titre_livre": r.titre_livre, "prix": r.prix, "note_produit": r.note_produit,
        "disponibilite": r.disponibilite, "categorie": r.categorie,
        "source_method": r.source_method,
    } for r in rows])

    col1, col2, col3 = st.columns(3)
    col1.metric("Livres en base", len(df_clean))
    col2.metric("Prix moyen", f"£{df_clean['prix'].mean():.2f}")
    col3.metric("Catégories distinctes", df_clean["categorie"].nunique())

    st.subheader("Répartition par catégorie")
    st.bar_chart(df_clean["categorie"].value_counts())

    st.subheader("Distribution des notes")
    st.bar_chart(df_clean["note_produit"].value_counts().sort_index())

    st.subheader("Données détaillées")
    st.dataframe(df_clean, use_container_width=True)
else:
    st.warning(
        "Aucune donnée en base. Nettoie tes données brutes via cleaning/clean_books.py "
        "puis insère-les avec insert_books() (database/db.py)."
    )
