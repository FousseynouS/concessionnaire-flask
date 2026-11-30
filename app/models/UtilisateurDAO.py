from typing import List, Optional

from sqlalchemy.orm import joinedload

from app.models import Modele, Version, Vehicule, Utilisateur
from app.models.SqliteORM import SqliteORM


class UtilisateurDAOInterface:

    def findById(self, utilisateur_id: int) -> Optional[Utilisateur]:
        pass

    def findByEmail(self, email: str) -> Optional[Utilisateur]:
        pass

    def creer(self, email: str, mdp_hash: str, nom: str, role: str) -> int:
        pass

    def favoris(self, utilisateur_id: int) -> List[Vehicule]:
        pass

    def idsFavoris(self, utilisateur_id: int) -> set:
        pass

    def ajouterFavori(self, utilisateur_id: int, vehicule_id: int) -> bool:
        pass

    def retirerFavori(self, utilisateur_id: int, vehicule_id: int) -> bool:
        pass


class UtilisateurSqliteORM(SqliteORM, UtilisateurDAOInterface):

    def findById(self, utilisateur_id):
        session = self.connect()
        try:
            return session.get(Utilisateur, utilisateur_id)
        finally:
            session.close()

    def findByEmail(self, email):
        session = self.connect()
        try:
            return session.query(Utilisateur).filter_by(email=email).first()
        finally:
            session.close()

    def creer(self, email, mdp_hash, nom, role="client"):
        session = self.connect()
        try:
            u = Utilisateur(email=email, mdp_hash=mdp_hash, nom=nom, role=role)
            session.add(u)
            session.commit()
            return u.id
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

    def favoris(self, utilisateur_id):
        session = self.connect()
        try:
            return (session.query(Vehicule)
                    .join(Vehicule.fans).filter(Utilisateur.id == utilisateur_id)
                    .options(joinedload(Vehicule.version).joinedload(Version.modele).joinedload(Modele.marque))
                    .order_by(Vehicule.prix).all())
        finally:
            session.close()

    def idsFavoris(self, utilisateur_id):
        session = self.connect()
        try:
            u = session.get(Utilisateur, utilisateur_id)
            return {v.id for v in u.favoris} if u else set()
        finally:
            session.close()

    def ajouterFavori(self, utilisateur_id, vehicule_id):
        session = self.connect()
        try:
            u = session.get(Utilisateur, utilisateur_id)
            v = session.get(Vehicule, vehicule_id)
            if u is None or v is None:
                return False
            if v not in u.favoris:  # deja favori : on ne cree pas une deuxieme ligne
                u.favoris.append(v)
                session.commit()
            return True
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

    def retirerFavori(self, utilisateur_id, vehicule_id):
        session = self.connect()
        try:
            u = session.get(Utilisateur, utilisateur_id)
            v = session.get(Vehicule, vehicule_id)
            if u is None or v is None or v not in u.favoris:
                return False
            u.favoris.remove(v)
            session.commit()
            return True
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()
