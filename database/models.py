"""
database/models.py — Définition des tables (Book, Car).
Séparé de db.py pour garder la structure claire à mesure que le projet grossit.
"""

from sqlalchemy import Column, Integer, String, Float, DateTime
from sqlalchemy.orm import declarative_base
from datetime import datetime

Base = declarative_base()


class Book(Base):
    __tablename__ = "books"

    id = Column(Integer, primary_key=True, autoincrement=True)
    titre_livre = Column(String, nullable=False)
    prix = Column(Float)
    disponibilite = Column(String)
    lien = Column(String, unique=True)
    nb_produits_page = Column(Integer)
    nombre_reviews = Column(Integer)
    note_produit = Column(Integer)
    description = Column(String)
    categorie = Column(String)
    tax = Column(Float)
    source_method = Column(String)  # "selenium" ou "no-code"
    scraped_at = Column(DateTime, default=datetime.utcnow)


class Car(Base):
    __tablename__ = "cars"

    id = Column(Integer, primary_key=True, autoincrement=True)
    marque = Column(String)
    modele = Column(String)
    annee =  Column(Integer)
    prix = Column(Integer)
    kilometrage = Column(Integer)
    boite_vitesse = Column(String)
    region_vente = Column(String)
    lien = Column(String, unique=True)
    source_method = Column(String)  # "selenium" ou "no-code"
    scraped_at = Column(DateTime, default=datetime.utcnow)
