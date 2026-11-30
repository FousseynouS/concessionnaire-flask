"""Cree des annonces de vehicules d'occasion a partir des versions ADEME.

Lancement : .venv\\Scripts\\python generer_annonces.py [nombre]   (300 par defaut)

Tirage equilibre : BMW represente plus d'un tiers des lignes ADEME. Un tirage au hasard
parmi les versions remplirait le catalogue de BMW. On tire donc d'abord une marque (toutes
ont la meme chance), puis un modele de cette marque, puis une version de ce modele.
Chaque marque recoit d'abord une annonce, pour qu'aucune ne reste vide.

Regle de decote :
    prix = prix neuf x 0,85 ^ age x (1 - kilometrage / 300 000)
    - 15 % de valeur perdue par annee d'age ;
    - 1 % de plus tous les 3 000 km ;
    - jamais moins de 10 % du prix neuf ;
    - arrondi a la centaine d'euros inferieure.
Le prix demande ne depasse donc jamais le prix neuf.
"""
import random
import sys
from datetime import datetime, timedelta

from sqlalchemy.orm import sessionmaker

from app.models.base import Base, get_engine
from app.models import Marque, Vehicule

ANNEE_ACTUELLE = 2026
COULEURS = ["Blanc", "Noir", "Gris", "Argent", "Bleu", "Rouge", "Vert", "Beige"]


def prix_occasion(prix_neuf, age, kilometrage):
    coef = 0.85 ** age * (1 - kilometrage / 300_000)
    coef = max(coef, 0.10)
    return int(prix_neuf * coef) // 100 * 100


def nouvelle_annonce(marque):
    modele = random.choice([m for m in marque.modeles if m.versions])
    version = random.choice(modele.versions)
    age = random.randint(1, 8)
    kilometrage = age * random.randint(7_000, 20_000) + random.randint(0, 5_000)
    statut = random.choices(["disponible", "reserve", "vendu"], weights=[85, 10, 5])[0]
    return Vehicule(
        version=version,
        annee=ANNEE_ACTUELLE - age,
        kilometrage=kilometrage,
        couleur=random.choice(COULEURS),
        prix=prix_occasion(version.prix_neuf, age, kilometrage),
        statut=statut,
        date_mise_en_ligne=datetime.now() - timedelta(days=random.randint(0, 90),
                                                      minutes=random.randint(0, 1440)),
    )


def generer(nombre):
    random.seed(42)  # memes annonces a chaque generation sur une base vide
    engine = get_engine()
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)

    with Session() as session:
        if session.query(Vehicule).count() > 0:
            print("Des annonces existent déjà : rien n'est généré. Supprime la base pour repartir de zéro.")
            return

        marques = [m for m in session.query(Marque).order_by(Marque.nom).all() if m.modeles]
        if not marques:
            print("Aucune marque en base : lance d'abord import_ademe.py.")
            return

        annonces = []
        for i in range(nombre):
            # une par marque d'abord, puis une marque au hasard
            marque = marques[i] if i < len(marques) else random.choice(marques)
            annonce = nouvelle_annonce(marque)
            session.add(annonce)  # tout de suite, avant de tirer la suivante
            annonces.append(annonce)
        session.commit()

        print(f"Annonces créées : {len(annonces)}")
        print(f"Prix au-dessus du prix neuf : {sum(1 for a in annonces if a.prix > a.version.prix_neuf)}")
        par_marque = {}
        for a in annonces:
            nom = a.version.modele.marque.nom
            par_marque[nom] = par_marque.get(nom, 0) + 1
        print(f"Marques représentées : {len(par_marque)} sur {len(marques)}, "
              f"de {min(par_marque.values())} à {max(par_marque.values())} annonces par marque")


if __name__ == "__main__":
    generer(int(sys.argv[1]) if len(sys.argv) > 1 else 300)
