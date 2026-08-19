"""
cleaning/clean_books.py — Nettoie les CSV bruts de data/raw/ et produit
un CSV propre dans data/cleaned/, prêt pour la base de données.

Reprend directement les transformations validées dans le notebook :
typage, mapping des notes, ajout de nb_produits_page, suppression de 'lien'.
"""

import os
import glob
import pandas as pd

RAW_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "raw")
CLEANED_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "cleaned")


def clean_books_df(df: pd.DataFrame) -> pd.DataFrame:

    # TODO
    # Copie du dataframe
    df_clean = df.copy()

    # Sécurité : doublons complets et lignes sans titre/prix
    df_clean = df_clean.drop_duplicates()
    df_clean = df_clean.dropna(subset=["titre_livre", "prix"])

    # Conversion des types
    df_clean["prix"] = df_clean["prix"].astype(float)
    df_clean["nombre_reviews"] = df_clean["nombre_reviews"].astype(int)
    df_clean["tax"] = df_clean["tax"].astype(float)

    # Notes en valeurs numériques 
    mapping_note = {'One': 1, 'Two': 2, 'Three': 3, 'Four': 4, 'Five': 5}
    df_clean['note_produit'] = df_clean['note_produit'].map(mapping_note)

    # Variable nb_produits_page 
    df_clean['nb_produits_page'] = 20

    # Suppression de 'lien' 
    #df_clean = df_clean.drop(columns=['lien'])

    return df_clean.reset_index(drop=True)


def clean_books_file(raw_path: str) -> pd.DataFrame:
    df_raw = pd.read_csv(raw_path)
    df_clean = clean_books_df(df_raw)

    os.makedirs(CLEANED_DIR, exist_ok=True)
    out_path = os.path.join(CLEANED_DIR, "books_cleaned.csv")
    df_clean.to_csv(out_path, index=False)
    print(f"{len(df_clean)} lignes nettoyées -> {out_path}")
    return df_clean


if __name__ == "__main__":
    raw_files = sorted(glob.glob(os.path.join(RAW_DIR, "books_raw_*.csv")))
    if not raw_files:
        print("Aucun fichier brut trouvé dans data/raw/. Lance d'abord un scraping.")
    else:
        clean_books_file(raw_files[-1])