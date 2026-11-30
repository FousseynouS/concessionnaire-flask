from datetime import date

from app.models.DemandeEssaiDAO import DemandeEssaiSqliteORM
from app.models.DemandeEssai import STATUTS_ESSAI
from app.services.VehiculeService import VehiculeService
from app.services.config import db_uri_config


class EssaiService:

    def __init__(self, db_uri=None):
        db_uri = db_uri or db_uri_config()
        self.ddao = DemandeEssaiSqliteORM(db_uri)
        self.vehicules = VehiculeService(db_uri)

    def demander(self, utilisateur_id, vehicule_id, date_texte, message):
        """renvoie (True, None) si la demande est enregistree, sinon (False, la raison)"""
        try:
            date_souhaitee = date.fromisoformat(date_texte)
        except (TypeError, ValueError):
            return False, "Date invalide."
        if date_souhaitee < date.today():
            return False, "La date souhaitée est déjà passée."
        if self.vehicules.getVehiculeEnVente(vehicule_id) is None:
            return False, "Ce véhicule n'est plus en vente."
        self.ddao.creer(utilisateur_id, vehicule_id, date_souhaitee, (message or "").strip()[:1000])
        return True, None

    def parUtilisateur(self, utilisateur_id):
        return self.ddao.parUtilisateur(utilisateur_id)

    def toutes(self):
        return self.ddao.toutes()

    def repondre(self, demande_id, statut):
        if statut not in STATUTS_ESSAI or statut == "nouvelle":
            return False
        return self.ddao.changerStatut(demande_id, statut)
