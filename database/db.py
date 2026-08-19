"""
database/db.py — Connexion à la base et fonctions d'insertion.
Usage :
    from database.db import init_db, insert_books, insert_cars

    engine, Session = init_db()
    insert_books(df, Session, source_method="selenium")
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import pandas as pd
from database.models import Base, Book, Car

DB_PATH = "sqlite:///project.db"


def init_db(db_path: str = DB_PATH):
    engine = create_engine(db_path, echo=False)
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    return engine, Session


def insert_books(df, Session, source_method="selenium"):
    """Insère un DataFrame de livres NETTOYÉS (venant de data/cleaned/) dans la table books."""
    session = Session()
    count = 0
    for _, row in df.iterrows():
        if session.query(Book).filter_by(lien=row.get("lien")).first():
            continue
        session.add(Book(
            titre_livre=row.get("titre_livre"),
            prix=row.get("prix"),
            disponibilite=row.get("disponibilite"),
            lien=row.get("lien"),
            note_produit = row.get("note_produit"),
            nombre_reviews=row.get("nombre_reviews"),
            description = row.get("description"),
            categorie=row.get("categorie"),
            tax=row.get("tax"),
            nb_produits_page=row.get("nb_produits_page"),
            source_method=source_method,
        ))
        count += 1
    session.commit()
    session.close()
    print(f"{count} livres insérés.")


def insert_cars(df, Session, source_method="selenium"):
    """Insère un DataFrame de voitures NETTOYÉES (venant de data/cleaned/) dans la table cars."""
    session = Session()
    count = 0
    for _, row in df.iterrows():
        if session.query(Car).filter_by(lien=row.get("lien")).first():
            continue

        # Conversion pd.NA → None pour SQLite
        annee = None if row.get("annee") is pd.NA else row.get("annee")
        prix = None if row.get("prix") is pd.NA else row.get("prix")
        kilometrage = (
            None
            if row.get("kilometrage") is pd.NA
            else row.get("kilometrage")
        )
        session.add(Car(
            marque=row.get("marque"),
            modele=row.get("modele"),
            annee=row.get("annee"),
            prix=row.get("prix"),
            kilometrage=row.get("kilometrage"),
            boite_vitesse=row.get("boite_vitesse"),
            region_vente=row.get("region_vente"),
            lien=row.get("lien"),
            source_method=source_method,
        ))
        count += 1
    session.commit()
    session.close()
    print(f"{count} voitures insérées.")
