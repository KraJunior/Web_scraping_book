"""
cleaning/clean_gaaraas.py — Nettoie les CSV bruts de data/raw/ et produit
un CSV propre dans data/cleaned/, prêt pour insert_cars() en base.
"""

import os
import glob
import pandas as pd

RAW_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "raw")
CLEANED_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "cleaned")


def clean_gaaraas_df(df: pd.DataFrame) -> pd.DataFrame:
    df = df.drop_duplicates(subset="lien")
    df = df.dropna(subset=["prix", "marque"])
    # TODO

    # Copie du DataFrame pour le nettoyage
    df_gaaraas_clean = df.copy()

    # Voire les infos liées au DF
    df_gaaraas_clean.info()

    # Contrôle et observation des valeurs les plus fréquentes par colonnes
    for col in df_gaaraas_clean.columns:
        print(f"\n--- {col} ---")
        print(df_gaaraas_clean[col].value_counts().head(10))

    # Vérifions les valeurs manquantes
    print("Valeurs manquantes :\n")
    print(df_gaaraas_clean.isnull().sum())

    # Afficher toutes les valeurs manquantes
    df_gaaraas_clean[df_gaaraas_clean.isnull().any(axis=1)]

    # Afficher le lien des valleurs manquantes pour une verification manuelle
    print(df_gaaraas_clean.loc[44, 'lien'])
    print(df_gaaraas_clean.loc[122, 'lien'])
    print(df_gaaraas_clean.loc[160, 'lien'])
    print(df_gaaraas_clean  .loc[163, 'lien'])

    # Affichage des valeurs manquantes à la ligne 44
    df_gaaraas_clean[df_gaaraas_clean.isnull().any(axis=1)].T

    # Correction manuelle de la ligne 44 après vérification sur le site
    df_gaaraas_clean.loc[44, 'marque'] = 'Citroen'
    df_gaaraas_clean.loc[44, 'modele'] = 'C3'

    # Affichage après modification
    df_gaaraas_clean.loc[44]

    # Vérification finale
    df_gaaraas_clean.isnull().sum()

    # conversion de prix en str et suppression des espaces vides et valeur non numerique
    df_gaaraas_clean['annee'] = df_gaaraas_clean['annee'].astype(str).str.replace(r'[^\d]', '', regex=True)
    # Remplace les espace vide par NaN et conversion en int64
    df_gaaraas_clean['annee'] = df_gaaraas_clean['annee'].replace('', pd.NA).astype('Int64')

    # conversion de prix en str et suppression des espaces vides et valeur non numerique
    df_gaaraas_clean['prix'] = df_gaaraas_clean['prix'].astype(str).str.replace(r'[^\d]', '', regex=True)
    # Remplace les espace vide par NaN et conversion en int64
    df_gaaraas_clean['prix'] = df_gaaraas_clean['prix'].replace('', pd.NA).astype('Int64')

    # conversion de prix en str et suppression des espaces vides
    df_gaaraas_clean['kilometrage'] = df_gaaraas_clean['kilometrage'].astype(str).str.replace(r'[^\d]', '', regex=True)
    # Remplace les espace vide par NaN et conversion en int64
    df_gaaraas_clean['kilometrage'] = df_gaaraas_clean['kilometrage'].replace('', pd.NA).astype('Int64')

    # Affichage des nouveaux types
    print(df_gaaraas_clean["prix"].dtype)
    print(df_gaaraas_clean["annee"].dtype)
    print(df_gaaraas_clean["kilometrage"].dtype)

    # Affichage des nouveaux types
    df_gaaraas_clean.dtypes

    # Verifions l'existance des doublons
    print("Doublons complets :")
    print(df_gaaraas_clean.duplicated().sum())

    # Verifier les valeurs dupliquer dans chaque variable
    for col in df_gaaraas_clean.columns:
        print(col, ":", df_gaaraas_clean[col].duplicated().sum())

    # Suppression des espaces vides
    colonnes_texte = [
        'marque',
        'modele',
        'boite_vitesse',
        'region_vente'
    ]
    for col in colonnes_texte:
        df_gaaraas_clean[col] = df_gaaraas_clean[col].str.strip()

    # Affichage des valeurs après suppression des espaces vides
    for col in colonnes_texte:
        print(f"\n--- {col} ---")
        print(df_gaaraas_clean[col].unique())

    # Compter les voitures par marque
    print('Les voiture regroupés par marque\n')
    df_gaaraas_clean["marque"].value_counts()

    # Compter les voitures par prix
    print('Les voitures regroupés par prix\n')
    df_gaaraas_clean["prix"].value_counts()

    # Affichage du df
    df_gaaraas_clean.tail()

    # Vérification : doit afficher exactement 8 colonnes
    print(df_gaaraas_clean.shape)
    print(df_gaaraas_clean.columns.tolist())
    return df_gaaraas_clean.reset_index(drop=True)

def clean_gaaraas_file(raw_path: str) -> pd.DataFrame:
    df_raw = pd.read_csv(raw_path)
    df_clean = clean_gaaraas_df(df_raw)

    os.makedirs(CLEANED_DIR, exist_ok=True)
    out_path = os.path.join(CLEANED_DIR, "gaaraas_cleaned.csv")
    df_clean.to_csv(out_path, index=False)
    print(f"{len(df_clean)} lignes nettoyées -> {out_path}")
    return df_clean


if __name__ == "__main__":
    raw_files = sorted(glob.glob(os.path.join(RAW_DIR, "gaaraas_raw_*.csv")))
    if not raw_files:
        print("Aucun fichier brut trouvé dans data/raw/. Lance d'abord un scraping.")
    else:
        clean_gaaraas_file(raw_files[-1])
