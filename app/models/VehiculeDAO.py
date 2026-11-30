from typing import List, Optional, Tuple

from sqlalchemy import func
from sqlalchemy.orm import contains_eager

from app.models import Marque, Modele, Version, Vehicule
from app.models.SqliteORM import SqliteORM


class VehiculeDAOInterface:

    def rechercher(self, filtres: dict, tri: str, page: int, par_page: int) -> Tuple[List[Vehicule], int]:
        pass

    def findById(self, vehicule_id: int) -> Optional[Vehicule]:
        pass

    def findAll(self) -> List[Vehicule]:
        pass

    def autresDuModele(self, modele_id: int, sauf_id: int, limit: int) -> List[Vehicule]:
        pass

    def derniers(self, limit: int) -> List[Vehicule]:
        pass

    def compterDisponibles(self) -> int:
        pass

    def prixMoyenParEnergie(self) -> List[Tuple[str, float, int]]:
        pass

    def creer(self, valeurs: dict) -> int:
        pass

    def modifier(self, vehicule_id: int, valeurs: dict) -> bool:
        pass

    def supprimer(self, vehicule_id: int) -> bool:
        pass


class VehiculeSqliteORM(SqliteORM, VehiculeDAOInterface):

    # les tris autorises ; une valeur inconnue retombe sur "recent"
    TRIS = {
        "recent": Vehicule.date_mise_en_ligne.desc(),
        "prix": Vehicule.prix.asc(),
        "prix_desc": Vehicule.prix.desc(),
        "km": Vehicule.kilometrage.asc(),
    }

    def _query_with_relations(self, session):
        """vehicule, version, modele et marque en une seule requete avec jointures.

        Les jointures servent aussi aux filtres (marque, energie...). contains_eager dit a
        SQLAlchemy de remplir les relations avec ces memes jointures : pas de requete en plus
        par vehicule quand le template lit v.version.modele.marque.nom.
        """
        return (session.query(Vehicule)
                .join(Vehicule.version)
                .join(Version.modele)
                .join(Modele.marque)
                .options(contains_eager(Vehicule.version)
                         .contains_eager(Version.modele)
                         .contains_eager(Modele.marque)))

    def rechercher(self, filtres, tri="recent", page=1, par_page=20):
        session = self.connect()
        try:
            query = self._query_with_relations(session).filter(Vehicule.statut != "vendu")
            # chaque filtre rempli ajoute une condition ; un filtre vide n'ajoute rien
            if filtres.get("marque") is not None:
                query = query.filter(Marque.id == filtres["marque"])
            if filtres.get("energie"):
                query = query.filter(Version.energie == filtres["energie"])
            if filtres.get("carrosserie"):
                query = query.filter(Version.carrosserie == filtres["carrosserie"])
            if filtres.get("prix_max") is not None:
                query = query.filter(Vehicule.prix <= filtres["prix_max"])
            if filtres.get("km_max") is not None:
                query = query.filter(Vehicule.kilometrage <= filtres["km_max"])
            total = query.count()
            query = query.order_by(self.TRIS.get(tri, self.TRIS["recent"]), Vehicule.id)
            items = query.limit(par_page).offset((page - 1) * par_page).all()
            return items, total
        finally:
            session.close()

    def findById(self, vehicule_id):
        session = self.connect()
        try:
            return self._query_with_relations(session).filter(Vehicule.id == vehicule_id).first()
        finally:
            session.close()

    def findAll(self):
        session = self.connect()
        try:
            return (self._query_with_relations(session)
                    .order_by(Vehicule.date_mise_en_ligne.desc(), Vehicule.id.desc()).all())
        finally:
            session.close()

    def autresDuModele(self, modele_id, sauf_id, limit=4):
        session = self.connect()
        try:
            return (self._query_with_relations(session)
                    .filter(Modele.id == modele_id, Vehicule.id != sauf_id, Vehicule.statut != "vendu")
                    .order_by(Vehicule.prix).limit(limit).all())
        finally:
            session.close()

    def derniers(self, limit=6):
        session = self.connect()
        try:
            return (self._query_with_relations(session)
                    .filter(Vehicule.statut == "disponible")
                    .order_by(Vehicule.date_mise_en_ligne.desc()).limit(limit).all())
        finally:
            session.close()

    def compterDisponibles(self):
        session = self.connect()
        try:
            return session.query(Vehicule).filter(Vehicule.statut == "disponible").count()
        finally:
            session.close()

    def prixMoyenParEnergie(self):
        session = self.connect()
        try:
            return (session.query(Version.energie, func.avg(Vehicule.prix), func.count(Vehicule.id))
                    .join(Vehicule.version)
                    .filter(Vehicule.statut == "disponible")
                    .group_by(Version.energie)
                    .order_by(func.avg(Vehicule.prix)).all())
        finally:
            session.close()

    def creer(self, valeurs):
        session = self.connect()
        try:
            vehicule = Vehicule(**valeurs)
            session.add(vehicule)
            session.commit()
            return vehicule.id
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

    def modifier(self, vehicule_id, valeurs):
        session = self.connect()
        try:
            vehicule = session.get(Vehicule, vehicule_id)
            if vehicule is None:
                return False
            for cle, valeur in valeurs.items():
                setattr(vehicule, cle, valeur)
            session.commit()
            return True
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

    def supprimer(self, vehicule_id):
        session = self.connect()
        try:
            vehicule = session.get(Vehicule, vehicule_id)
            if vehicule is None:
                return False
            session.delete(vehicule)  # ses favoris et ses demandes d'essai partent avec lui
            session.commit()
            return True
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()
