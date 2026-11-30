"""Cree le compte concessionnaire (le formulaire d'inscription ne cree que des clients).

Lancement : .venv\\Scripts\\python creer_concessionnaire.py email nom
Le mot de passe est demande au clavier, il n'apparait ni a l'ecran ni dans l'historique.
"""
import sys
from getpass import getpass

from sqlalchemy.orm import sessionmaker
from werkzeug.security import generate_password_hash

from app.models.base import Base, get_engine
from app.models import Utilisateur


def creer(email, nom, mot_de_passe):
    engine = get_engine()
    Base.metadata.create_all(engine)
    with sessionmaker(bind=engine)() as session:
        if session.query(Utilisateur).filter_by(email=email).first():
            print(f"Un compte existe déjà pour {email}.")
            return
        session.add(Utilisateur(email=email, nom=nom, role="concessionnaire",
                                mdp_hash=generate_password_hash(mot_de_passe)))
        session.commit()
        print(f"Compte concessionnaire créé pour {email}.")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(1)
    mdp = getpass("Mot de passe : ")
    if len(mdp) < 8:
        print("8 caractères minimum.")
        sys.exit(1)
    creer(sys.argv[1], sys.argv[2], mdp)
