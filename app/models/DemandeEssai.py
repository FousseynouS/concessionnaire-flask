from datetime import datetime
from sqlalchemy import Column, Integer, String, Date, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from app.models.base import Base, BaseModelMixin

STATUTS_ESSAI = {"nouvelle": "Nouvelle", "acceptee": "Acceptée", "refusee": "Refusée"}


class DemandeEssai(Base, BaseModelMixin):
    __tablename__ = "demandes_essai"

    id = Column(Integer, primary_key=True, autoincrement=True)
    utilisateur_id = Column(Integer, ForeignKey("utilisateurs.id"), nullable=False)
    vehicule_id = Column(Integer, ForeignKey("vehicules.id"), nullable=False)
    date_souhaitee = Column(Date, nullable=False)
    message = Column(String)
    statut = Column(String, nullable=False, default="nouvelle")
    date_envoi = Column(DateTime, nullable=False, default=datetime.now)

    utilisateur = relationship("Utilisateur", back_populates="demandes")
    vehicule = relationship("Vehicule", back_populates="demandes")

    @property
    def statut_libelle(self):
        return STATUTS_ESSAI.get(self.statut, self.statut)
