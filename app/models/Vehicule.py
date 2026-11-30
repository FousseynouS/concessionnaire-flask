from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from app.models.base import Base, BaseModelMixin
from app.models.associations import favoris

STATUTS = {"disponible": "Disponible", "reserve": "Réservé", "vendu": "Vendu"}


class Vehicule(Base, BaseModelMixin):
    """une annonce : un vehicule d'occasion en vente"""
    __tablename__ = "vehicules"

    id = Column(Integer, primary_key=True, autoincrement=True)
    version_id = Column(Integer, ForeignKey("versions.id"), nullable=False)
    annee = Column(Integer, nullable=False)
    kilometrage = Column(Integer, nullable=False)
    couleur = Column(String, nullable=False)
    prix = Column(Integer, nullable=False)
    statut = Column(String, nullable=False, default="disponible")
    date_mise_en_ligne = Column(DateTime, nullable=False, default=datetime.now)

    version = relationship("Version", back_populates="vehicules")
    fans = relationship("Utilisateur", secondary=favoris, back_populates="favoris")
    # retirer une annonce supprime aussi ses demandes d'essai
    demandes = relationship("DemandeEssai", back_populates="vehicule", cascade="all, delete-orphan")

    @property
    def statut_libelle(self):
        return STATUTS.get(self.statut, self.statut)
