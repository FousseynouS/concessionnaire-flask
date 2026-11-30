from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.orm import relationship
from app.models.base import Base, BaseModelMixin
from app.models.associations import favoris


class Utilisateur(Base, BaseModelMixin):
    __tablename__ = "utilisateurs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String, nullable=False, unique=True)
    mdp_hash = Column(String(255), nullable=False)
    nom = Column(String, nullable=False)
    role = Column(String, nullable=False, default="client")  # client ou concessionnaire
    date_inscription = Column(DateTime, nullable=False, default=datetime.now)

    favoris = relationship("Vehicule", secondary=favoris, back_populates="fans")
    demandes = relationship("DemandeEssai", back_populates="utilisateur")

    @property
    def est_concessionnaire(self):
        return self.role == "concessionnaire"
