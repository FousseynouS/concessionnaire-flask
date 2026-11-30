from typing import List, Tuple

from sqlalchemy import func, and_
from sqlalchemy.orm import joinedload

from app.models import Marque, Modele, Version, Vehicule
from app.models.SqliteORM import SqliteORM


class CatalogueDAOInterface:
    """les donnees de reference : marques, modeles, versions"""

    def marquesAvecNbDisponibles(self) -> List[Tuple[Marque, int]]:
        pass

    def energies(self) -> List[str]:
        pass

    def carrosseries(self) -> List[str]:
        pass

    def modelesAvecPhoto(self) -> List[Modele]:
        pass

    def versions(self) -> List[Version]:
        pass

    def versionExiste(self, version_id: int) -> bool:
        pass


class CatalogueSqliteORM(SqliteORM, CatalogueDAOInterface):

    def marquesAvecNbDisponibles(self):
        session = self.connect()
        try:
            # jointures externes : une marque sans vehicule disponible apparait avec 0
            return (session.query(Marque, func.count(Vehicule.id))
                    .outerjoin(Marque.modeles)
                    .outerjoin(Modele.versions)
                    .outerjoin(Vehicule, and_(Vehicule.version_id == Version.id,
                                              Vehicule.statut == "disponible"))
                    .group_by(Marque.id)
                    .order_by(Marque.nom).all())
        finally:
            session.close()

    def energies(self):
        session = self.connect()
        try:
            return [e for (e,) in session.query(Version.energie).distinct().order_by(Version.energie)]
        finally:
            session.close()

    def carrosseries(self):
        session = self.connect()
        try:
            return [c for (c,) in session.query(Version.carrosserie).distinct()
                    .filter(Version.carrosserie.isnot(None)).order_by(Version.carrosserie)]
        finally:
            session.close()

    def modelesAvecPhoto(self):
        session = self.connect()
        try:
            return (session.query(Modele).join(Modele.marque)
                    .options(joinedload(Modele.marque))
                    .filter(Modele.photo.isnot(None))
                    .order_by(Marque.nom, Modele.nom).all())
        finally:
            session.close()

    def versions(self):
        session = self.connect()
        try:
            return (session.query(Version).join(Version.modele).join(Modele.marque)
                    .options(joinedload(Version.modele).joinedload(Modele.marque))
                    .order_by(Marque.nom, Modele.nom, Version.description, Version.id).all())
        finally:
            session.close()

    def versionExiste(self, version_id):
        session = self.connect()
        try:
            return session.get(Version, version_id) is not None
        finally:
            session.close()
