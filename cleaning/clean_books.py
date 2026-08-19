"""
cleaning/clean_books.py — Nettoie les CSV bruts de data/raw/ et produit
un CSV propre dans data/cleaned/, prêt pour la base de données.

Reprend directement les transformations validées dans le notebook :
typage, mapping des notes, ajout de nb_produits_page et conservation de 'lien'.
"""

import os
import glob
import pandas as pd


RAW_DIR = os.path.join(os.path.dirname(__file__),"..","data","raw")

CLEANED_DIR = os.path.join(os.path.dirname(__file__),"..","data","cleaned")


def clean_books_df(df_book: pd.DataFrame) -> pd.DataFrame:

    # Copie du DataFrame
    df_book_clean = df_book.copy()

    # Sécurité : doublons complets et lignes sans titre/prix
    df_book_clean = df_book_clean.drop_duplicates()

    df_book_clean = df_book_clean.dropna(
        subset=["titre_livre", "prix"]
    )

    # Conversion des types
    df_book_clean["prix"] = df_book_clean["prix"].astype(float)

    df_book_clean["nombre_reviews"] = (df_book_clean["nombre_reviews"].astype(int))

    df_book_clean["tax"] = (df_book_clean["tax"].astype(float))

    # Notes en valeurs numériques
    mapping_note = {
        "One": 1,
        "Two": 2,
        "Three": 3,
        "Four": 4,
        "Five": 5
    }

    df_book_clean["note_produit"] = (
        df_book_clean["note_produit"].map(mapping_note)
    )

    # Nombre de produits par page
    df_book_clean["nb_produits_page"] = 20

    # Le lien est volontairement conservé
    # car il fait partie du dataset final.

    return df_book_clean.reset_index(drop=True)


def clean_books_file(raw_path: str) -> pd.DataFrame:

    df_raw = pd.read_csv(raw_path)

    df_book_clean = clean_books_df(df_raw)

    os.makedirs(CLEANED_DIR,exist_ok=True)

    out_path = os.path.join(CLEANED_DIR,"books_cleaned.csv")

    df_book_clean.to_csv(out_path,index=False)

    print(f"{len(df_book_clean)} lignes nettoyées -> {out_path}")

    return df_book_clean


if __name__ == "__main__":

    raw_files = sorted(glob.glob(os.path.join(RAW_DIR,"books_raw_*.csv")))

    if not raw_files:

        print("Aucun fichier brut trouvé dans data/raw/. ""Lance d'abord un scraping.")

    else:

        clean_books_file(raw_files[-1])