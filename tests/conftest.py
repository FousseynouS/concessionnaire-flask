"""Une base temporaire, remplie une fois pour toute la session de tests.

Elle part d'un extrait du CSV ADEME (tests/donnees/ademe-extrait.csv, 44 lignes) :
une ligne par marque (37), des descriptions aux accents abimes, une voiture sans CO2,
et trois lignes copiees en double. La vraie base n'est jamais touchee.
"""
import os
import sys
from pathlib import Path

import pytest

RACINE = Path(__file__).resolve().parent.parent
EXTRAIT = Path(__file__).resolve().parent / "donnees" / "ademe-extrait.csv"
sys.path.insert(0, str(RACINE))

MDP_ADMIN = "admin-essai-123"
MDP_CLIENT = "client-essai-123"


@pytest.fixture(scope="session")
def app(tmp_path_factory):
    # avant tout import de l'application : la base par defaut devient le fichier temporaire
    os.environ["CONCESSIONNAIRE_DB"] = str(tmp_path_factory.mktemp("db") / "essai.db")

    import import_ademe
    import generer_annonces
    import creer_concessionnaire
    from app import create_app

    import_ademe.importer(EXTRAIT)
    generer_annonces.generer(80)
    creer_concessionnaire.creer("admin@essai.test", "Garage essai", MDP_ADMIN)

    app = create_app()
    app.config["TESTING"] = True
    return app


@pytest.fixture
def session_db(app):
    """une session SQLAlchemy pour regarder directement dans la base"""
    from sqlalchemy.orm import sessionmaker
    from app.models.base import get_engine
    with sessionmaker(bind=get_engine())() as s:
        yield s


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def client_connecte(app):
    """un client inscrit et connecte ; meme compte pour tous les tests"""
    c = app.test_client()
    r = c.post("/auth/connexion", data={"email": "client@essai.test", "mdp": MDP_CLIENT})
    if r.status_code != 302:  # premier test : le compte n'existe pas encore
        c.post("/auth/inscription", data={"nom": "Client essai", "email": "client@essai.test",
                                          "mdp": MDP_CLIENT, "mdp2": MDP_CLIENT})
    return c


@pytest.fixture
def admin(app):
    c = app.test_client()
    c.post("/auth/connexion", data={"email": "admin@essai.test", "mdp": MDP_ADMIN})
    return c


@pytest.fixture
def vehicule_dispo(app):
    """une annonce neuve, creee pour le test, pour ne pas dependre des autres tests"""
    from app.services.VehiculeService import VehiculeService
    from app.services.CatalogueService import CatalogueService
    with app.app_context():
        version = CatalogueService().versions()[0]
        vid = VehiculeService().creer({"version_id": version.id, "annee": 2022, "kilometrage": 30000,
                                       "couleur": "Bleu", "prix": min(15000, version.prix_neuf),
                                       "statut": "disponible"})
    return vid
