from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship
from app.models.base import Base, BaseModelMixin


class Marque(Base, BaseModelMixin):
    __tablename__ = "marques"

    id = Column(Integer, primary_key=True, autoincrement=True)
    nom = Column(String, nullable=False, unique=True)

    modeles = relationship("Modele", back_populates="marque", order_by="Modele.nom")
