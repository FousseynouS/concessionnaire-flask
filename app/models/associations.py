from sqlalchemy import Table, Column, Integer, ForeignKey
from app.models.base import Base

# un utilisateur a plusieurs vehicules favoris, un vehicule est le favori de plusieurs utilisateurs
# la cle primaire sur les deux colonnes empeche d'avoir deux fois le meme favori
favoris = Table(
    "favoris",
    Base.metadata,
    Column("utilisateur_id", Integer, ForeignKey("utilisateurs.id", ondelete="CASCADE"), primary_key=True),
    Column("vehicule_id", Integer, ForeignKey("vehicules.id", ondelete="CASCADE"), primary_key=True),
)
