# importer tous les modeles ici permet a SQLAlchemy de resoudre les relationship("...")
# des qu'on importe app.models, quel que soit le modele utilise en premier
from app.models.Marque import Marque
from app.models.Modele import Modele
from app.models.Version import Version
from app.models.Vehicule import Vehicule
from app.models.Utilisateur import Utilisateur
from app.models.DemandeEssai import DemandeEssai

__all__ = ["Marque", "Modele", "Version", "Vehicule", "Utilisateur", "DemandeEssai"]
