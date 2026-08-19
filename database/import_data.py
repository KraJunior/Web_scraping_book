import pandas as pd

from database.db import init_db, insert_books, insert_cars


# Initialisation de la base
engine, Session = init_db()

# Lecture des CSV nettoyés
df_books = pd.read_csv("data/cleaned/book_scraping.csv")
df_gaaraas = pd.read_csv("data/cleaned/gaaraas_scraping.csv")

# Import dans SQLite
insert_books(df_books, Session, source_method="selenium")
insert_cars(df_gaaraas, Session, source_method="selenium")

print("Import terminé avec succès.")