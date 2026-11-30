"""Remplit marques, modeles et versions depuis le CSV ADEME Car Labelling.

Lancement : .venv\\Scripts\\python import_ademe.py
Relancer le script ne cree pas de doublons.
"""
import csv
from pathlib import Path

from sqlalchemy.orm import sessionmaker

from app.models.base import Base, get_engine
from app.models import Marque, Modele, Version

CSV = Path(__file__).parent / "data" / "ademe-car-labelling.csv"

# noms abimes dans le fichier, ou dont la casse normale serait fausse
MARQUES = {
    "B.M.W.": "BMW",
    "M.G.": "MG",
    "LAMBORGHIN": "Lamborghini",
    "ROLLS ROYC": "Rolls-Royce",
    "DS": "DS",
    "CITROEN": "Citroën",
}

# modeles que la regle generale (voir nom_modele) ecrirait mal
MODELES = {
    "IX": "iX",
    "IX3": "iX3",
    "I 10": "i10",
    "I 30": "i30",
    "E": "e",
    "E-TRON GT": "e-tron GT",
    "E 53 AMG": "E 53 AMG",
    "EQA 250": "EQA 250",
    "EQA 350": "EQA 350",
    "EQB 350": "EQB 350",
    "SANTA FE": "Santa Fe",
}


def nom_marque(brut):
    return MARQUES.get(brut, brut.title())


def nom_modele(brut):
    """KANGOO -> Kangoo, CX-5 -> CX-5, C3 AIRCROSS -> C3 Aircross"""
    if brut in MODELES:
        return MODELES[brut]
    mots = []
    for mot in brut.split(" "):
        morceaux = []
        for m in mot.split("-"):
            # un morceau avec un chiffre ou de deux lettres est un code : on le laisse en majuscules
            if any(c.isdigit() for c in m) or len(m) <= 2:
                morceaux.append(m)
            else:
                morceaux.append(m.capitalize())
        mots.append("-".join(morceaux))
    return " ".join(mots)


def reparer(texte):
    """Une partie du fichier a ses accents encodes deux fois : 'Coupé' y est ecrit 'CoupÃ©'.
    On refait le chemin a l'envers : les caracteres redeviennent les octets d'origine,
    relus en UTF-8. Si ca echoue, le texte n'etait pas abime : on le garde tel quel."""
    if "Ã" in texte or "Â" in texte:
        try:
            texte = texte.encode("cp1252").decode("utf-8")
        except (UnicodeEncodeError, UnicodeDecodeError):
            pass
    return " ".join(texte.split())  # espaces multiples ou insecables -> une espace simple


def nombre(texte, type_=float):
    """'96,000' -> 96.0 ; case vide -> None (et pas 0)"""
    texte = texte.strip()
    if texte == "":
        return None
    return type_(float(texte.replace(",", ".")))


def cle_version(modele_id, v):
    """ce qui distingue deux versions : toutes les colonnes qu'on garde"""
    return (modele_id, v["description"], v["energie"], v["carrosserie"], v["gamme"], v["boite"],
            v["puissance_fiscale"], v["puissance_kw"], v["poids"], v["co2"], v["prix_neuf"])


def importer(chemin=CSV):
    engine = get_engine()
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)

    with open(chemin, encoding="utf-8-sig", newline="") as f:
        lignes = list(csv.DictReader(f, delimiter=";"))

    with Session() as session:
        # ce qui est deja en base, pour ne rien creer deux fois
        marques = {m.nom: m for m in session.query(Marque).all()}
        modeles = {(m.marque.nom, m.nom): m for m in session.query(Modele).all()}
        deja = {cle_version(v.modele_id, v.to_dict()) for v in session.query(Version).all()}

        nouvelles = 0
        for ligne in lignes:
            nom_m = nom_marque(ligne["Marque"])
            if nom_m not in marques:
                marques[nom_m] = Marque(nom=nom_m)
                session.add(marques[nom_m])

            nom_mod = nom_modele(ligne["Modèle"])
            if (nom_m, nom_mod) not in modeles:
                modeles[(nom_m, nom_mod)] = Modele(nom=nom_mod, marque=marques[nom_m])
                session.add(modeles[(nom_m, nom_mod)])
                session.flush()  # donne un id au modele, utilise dans la cle des versions

            modele = modeles[(nom_m, nom_mod)]
            valeurs = {
                "description": reparer(ligne["Description Commerciale"]),
                "energie": ligne["Energie"].strip(),
                "carrosserie": ligne["Carrosserie"].strip() or None,
                "gamme": ligne["Gamme"].strip() or None,
                "boite": ligne["Type de boite"].strip() or None,
                "puissance_fiscale": nombre(ligne["Puissance fiscale"], int),
                "puissance_kw": nombre(ligne["Puissance maximale"]),
                "poids": nombre(ligne["Poids à vide"], int),
                "co2": nombre(ligne["CO2 vitesse mixte Min"]),
                "prix_neuf": nombre(ligne["Prix véhicule"], int),
            }
            cle = cle_version(modele.id, valeurs)
            if cle in deja:
                continue  # deja en base, ou ligne identique a une ligne precedente
            deja.add(cle)
            session.add(Version(modele=modele, **valeurs))
            nouvelles += 1

        session.commit()

        print(f"Lignes lues : {len(lignes)}")
        print(f"Versions ajoutées : {nouvelles}")
        print(f"En base : {session.query(Marque).count()} marques, "
              f"{session.query(Modele).count()} modèles, {session.query(Version).count()} versions")
        print(f"Versions sans prix neuf : {session.query(Version).filter(Version.prix_neuf.is_(None)).count()}")


if __name__ == "__main__":
    importer()
