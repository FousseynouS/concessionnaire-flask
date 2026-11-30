from sqlalchemy import Column, Integer, String, Float, ForeignKey
from sqlalchemy.orm import relationship
from app.models.base import Base, BaseModelMixin

# La base garde les codes de l'ADEME tels quels : le filtre du catalogue travaille dessus.
# La traduction pour le client se fait ici, dans le modele, une seule fois pour tout le site.
ENERGIES = {
    "ESSENCE": "Essence",
    "GAZOLE": "Diesel",
    "ESS+ELEC HNR": "Hybride essence",
    "GAZ+ELEC HNR": "Hybride diesel",
    "ELEC+ESSENC HR": "Hybride rechargeable essence",
    "ELEC+GAZOLE HR": "Hybride rechargeable diesel",
    "ELECTRIC": "Électrique",
    "SUPERETHANOL": "Superéthanol",
    "ESS+G.P.L.": "Essence et GPL",
}

CARROSSERIES = {
    "BERLINE": "Berline",
    "BREAK": "Break",
    "CABRIOLET": "Cabriolet",
    "COMBISPACE": "Ludospace",
    "COUPE": "Coupé",
    "MINIBUS": "Minibus",
    "MINISPACE": "Minispace",
    "MONOSPACE": "Monospace",
    "MONOSPACE COMPACT": "Monospace compact",
    "TS TERRAINS/CHEMINS": "SUV et 4x4",
}

BOITES = {
    "AUTOMATIQUE": "Automatique",
    "MECANIQUE": "Manuelle",
    "VARIATION CONTINUE": "Automatique (variation continue)",
    "VARIATION ELECTRIQUE": "Automatique (électrique)",
}


class Version(Base, BaseModelMixin):
    __tablename__ = "versions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    modele_id = Column(Integer, ForeignKey("modeles.id"), nullable=False)
    description = Column(String, nullable=False)
    energie = Column(String, nullable=False)
    carrosserie = Column(String)
    gamme = Column(String)
    boite = Column(String)
    puissance_fiscale = Column(Integer)
    puissance_kw = Column(Float)      # vide pour les electriques
    poids = Column(Integer)           # kg, a vide
    co2 = Column(Float)               # g/km en cycle mixte, vide pour les electriques
    prix_neuf = Column(Integer, nullable=False)

    modele = relationship("Modele", back_populates="versions")
    vehicules = relationship("Vehicule", back_populates="version")

    @property
    def energie_libelle(self):
        return ENERGIES.get(self.energie, self.energie)

    @property
    def carrosserie_libelle(self):
        return CARROSSERIES.get(self.carrosserie, self.carrosserie)

    @property
    def boite_libelle(self):
        return BOITES.get(self.boite, self.boite)
