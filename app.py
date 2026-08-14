import streamlit as st

st.set_page_config(
    page_title="Projet Data Collection — Books & Gaaraas",
    page_icon=" ",
    layout="wide",
)

st.title("Projet de fin d'annee — Data Collection")

st.markdown("""
Bienvenue sur l'application du projet. Utilise le menu à gauche pour naviguer :

- **Books** — scraping en direct de Books to Scrape, téléchargement des données
  brutes, dashboard des données nettoyées
- **Gaaraas** — même logique pour les annonces de voitures Gaaraas
- **Formulaires** — accès aux formulaires Kobo Toolbox et Google Forms

---

**Pipeline de donnees :**
`scrapers/` (extraction brute → sauvegardée dans `data/raw/`) →
`cleaning/` (nettoyage → sauvegardé dans `data/cleaned/`) →
`database/` (insertion en base `project.db`, table `books` ou `cars`)

**Méthodes comparées :** Selenium (coding) vs Web Scraper (no-code) — la colonne
`source_method` en base trace l'origine de chaque ligne.
""")

st.sidebar.success("Sélectionne une page ci-dessus")
