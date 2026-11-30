from app.models.CatalogueDAO import CatalogueSqliteORM
from app.services.config import db_uri_config


class CatalogueService:

    def __init__(self, db_uri=None):
        self.cdao = CatalogueSqliteORM(db_uri or db_uri_config())

    def marquesAvecNbDisponibles(self):
        return self.cdao.marquesAvecNbDisponibles()

    def listesDesFiltres(self):
        """ce qu'il faut pour remplir les listes deroulantes du catalogue"""
        return {
            "marques": [m for m, _ in self.cdao.marquesAvecNbDisponibles()],
            "energies": self.cdao.energies(),
            "carrosseries": self.cdao.carrosseries(),
        }

    def modelesAvecPhoto(self):
        return self.cdao.modelesAvecPhoto()

    def versions(self):
        return self.cdao.versions()

    def versionExiste(self, version_id):
        return self.cdao.versionExiste(version_id)
