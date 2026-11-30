import os
from datetime import datetime
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base

# la base declarative, creee une seule fois et importee par tous les modeles
Base = declarative_base()


class BaseModelMixin:
    """comportements communs a tous les modeles"""

    def __getitem__(self, item):
        if hasattr(self, item):
            return getattr(self, item)
        raise KeyError(f"L'objet '{self.__class__.__name__}' n'a pas l'attribut '{item}'")

    def to_dict(self):
        """retourne les colonnes de l'objet sous forme de dictionnaire"""
        result = {}
        for col in self.__table__.columns:
            val = getattr(self, col.name)
            if isinstance(val, datetime):
                val = val.strftime("%Y-%m-%d %H:%M:%S")
            result[col.name] = val
        return result


def chemin_db_par_defaut():
    """app/concessionnaire.db, ou le fichier donne par la variable CONCESSIONNAIRE_DB (base de test)"""
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    return os.environ.get("CONCESSIONNAIRE_DB", os.path.join(base_dir, "concessionnaire.db"))


def get_engine(db_uri=None):
    """cree le moteur, sur la base par defaut si on ne donne rien"""
    if db_uri is None:
        db_uri = f"sqlite:///{chemin_db_par_defaut()}"
    return create_engine(db_uri, echo=False)
