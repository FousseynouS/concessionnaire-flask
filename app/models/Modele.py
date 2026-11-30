from sqlalchemy import Column, Integer, String, ForeignKey, UniqueConstraint
from sqlalchemy.orm import relationship
from app.models.base import Base, BaseModelMixin

IMAGE_PAR_DEFAUT = "img/defaut.svg"


class Modele(Base, BaseModelMixin):
    __tablename__ = "modeles"
    __table_args__ = (UniqueConstraint("marque_id", "nom"),)

    id = Column(Integer, primary_key=True, autoincrement=True)
    marque_id = Column(Integer, ForeignKey("marques.id"), nullable=False)
    nom = Column(String, nullable=False)

    # photo telechargee par photos_wikipedia.py, chemin relatif a app/static
    photo = Column(String)
    photo_auteur = Column(String)
    photo_licence = Column(String)
    photo_source = Column(String)  # lien vers la page du fichier sur Wikimedia

    marque = relationship("Marque", back_populates="modeles")
    versions = relationship("Version", back_populates="modele")

    @property
    def image(self):
        """la photo si on en a une, sinon l'image par defaut"""
        return self.photo or IMAGE_PAR_DEFAUT

    @property
    def nom_complet(self):
        return f"{self.marque.nom} {self.nom}"
