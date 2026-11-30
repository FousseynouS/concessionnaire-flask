from typing import List, Optional

from sqlalchemy.orm import joinedload

from app.models import Modele, Version, Vehicule, DemandeEssai
from app.models.SqliteORM import SqliteORM


class DemandeEssaiDAOInterface:

    def creer(self, utilisateur_id: int, vehicule_id: int, date_souhaitee, message: str) -> int:
        pass

    def parUtilisateur(self, utilisateur_id: int) -> List[DemandeEssai]:
        pass

    def toutes(self) -> List[DemandeEssai]:
        pass

    def changerStatut(self, demande_id: int, statut: str) -> bool:
        pass


class DemandeEssaiSqliteORM(SqliteORM, DemandeEssaiDAOInterface):

    def _query_with_relations(self, session):
        return session.query(DemandeEssai).options(
            joinedload(DemandeEssai.utilisateur),
            joinedload(DemandeEssai.vehicule).joinedload(Vehicule.version)
            .joinedload(Version.modele).joinedload(Modele.marque),
        )

    def creer(self, utilisateur_id, vehicule_id, date_souhaitee, message):
        session = self.connect()
        try:
            d = DemandeEssai(utilisateur_id=utilisateur_id, vehicule_id=vehicule_id,
                             date_souhaitee=date_souhaitee, message=message)
            session.add(d)
            session.commit()
            return d.id
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

    def parUtilisateur(self, utilisateur_id):
        session = self.connect()
        try:
            return (self._query_with_relations(session)
                    .filter(DemandeEssai.utilisateur_id == utilisateur_id)
                    .order_by(DemandeEssai.date_envoi.desc()).all())
        finally:
            session.close()

    def toutes(self):
        session = self.connect()
        try:
            return self._query_with_relations(session).order_by(DemandeEssai.date_envoi.desc()).all()
        finally:
            session.close()

    def changerStatut(self, demande_id, statut):
        session = self.connect()
        try:
            d = session.get(DemandeEssai, demande_id)
            if d is None:
                return False
            d.statut = statut
            session.commit()
            return True
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()
