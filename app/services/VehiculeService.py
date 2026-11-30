from app.models.VehiculeDAO import VehiculeSqliteORM
from app.models.Vehicule import STATUTS
from app.services.config import db_uri_config

PAR_PAGE = 20


class VehiculeService:

    def __init__(self, db_uri=None):
        self.vdao = VehiculeSqliteORM(db_uri or db_uri_config())

    def rechercher(self, filtres, tri, page):
        items, total = self.vdao.rechercher(filtres, tri, page, PAR_PAGE)
        nb_pages = max(1, (total + PAR_PAGE - 1) // PAR_PAGE)
        return items, total, nb_pages

    def getVehicule(self, vehicule_id):
        return self.vdao.findById(vehicule_id)

    def getVehiculeEnVente(self, vehicule_id):
        """None si le vehicule n'existe pas ou s'il est vendu : la fiche repond 404 dans les deux cas"""
        v = self.vdao.findById(vehicule_id)
        if v is None or v.statut == "vendu":
            return None
        return v

    def getTous(self):
        return self.vdao.findAll()

    def autresDuModele(self, vehicule):
        return self.vdao.autresDuModele(vehicule.version.modele_id, vehicule.id)

    def derniers(self):
        return self.vdao.derniers(6)

    def compterDisponibles(self):
        return self.vdao.compterDisponibles()

    def prixMoyenParEnergie(self):
        return self.vdao.prixMoyenParEnergie()

    def creer(self, valeurs):
        return self.vdao.creer(valeurs)

    def modifier(self, vehicule_id, valeurs):
        return self.vdao.modifier(vehicule_id, valeurs)

    def changerStatut(self, vehicule_id, statut):
        if statut not in STATUTS:
            return False
        return self.vdao.modifier(vehicule_id, {"statut": statut})

    def supprimer(self, vehicule_id):
        return self.vdao.supprimer(vehicule_id)
