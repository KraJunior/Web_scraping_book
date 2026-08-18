"""
database/db.py — Connexion à la base et fonctions d'insertion.
Usage :
    from database.db import init_db, insert_books, insert_cars

    engine, Session = init_db()
    insert_books(df, Session, source_method="selenium")
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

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
        if session.query(Book).filter_by(product_url=row.get("lien_produit")).first():
            continue
        session.add(Book(
            titre_livre=row.get("titre_livre"),
            prix=row.get("prix"),
            disponibilite=row.get("disponibilite"),
            lien_produit=row.get("lien_produit"),
            note_produit = row.get("note_produit"),
            nombre_reviews=row.get("nombre_reviews"),
            description = row.get("description"),
            categorie=row.get("categorie"),
            tax=row.get("tax"),
            nbre_produits_page=row.get("nb_produits_page"),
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
        if session.query(Car).filter_by(listing_url=row.get("listing_url")).first():
            continue
        session.add(Car(
            marque=row.get("marque"),
            modele=row.get("modele"),
            annee=row.get("annee"),
            prix=row.get("prix"),
            kilometrage=row.get("kilometrage"),
            boite_vitesse=row.get("boite_vitesse"),
            region_vente=row.get("localisation"),
            lien_produit=row.get("lien_produit"),
            source_method=source_method,
        ))
        count += 1
    session.commit()
    session.close()
    print(f"{count} voitures insérées.")
