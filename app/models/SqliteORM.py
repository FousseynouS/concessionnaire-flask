from sqlalchemy.orm import sessionmaker
from app.models.base import get_engine


class SqliteORM:
    """ce que tous les DAO ont en commun : le moteur et la fabrique de sessions"""

    def __init__(self, db_uri=None):
        self.engine = get_engine(db_uri)
        self.SessionFactory = sessionmaker(bind=self.engine, expire_on_commit=False)

    def connect(self):
        """retourne une nouvelle session SQLAlchemy"""
        return self.SessionFactory()
