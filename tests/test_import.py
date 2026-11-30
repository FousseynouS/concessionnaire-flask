import io
import contextlib

import import_ademe
from import_ademe import nom_marque, nom_modele, nombre, reparer
from conftest import EXTRAIT


def test_noms_de_marque_corriges():
    assert nom_marque("B.M.W.") == "BMW"
    assert nom_marque("LAMBORGHIN") == "Lamborghini"
    assert nom_marque("ROLLS ROYC") == "Rolls-Royce"
    assert nom_marque("M.G.") == "MG"
    assert nom_marque("RENAULT") == "Renault"
    assert nom_marque("ALFA ROMEO") == "Alfa Romeo"


def test_noms_de_modele():
    assert nom_modele("KANGOO") == "Kangoo"
    assert nom_modele("CX-5") == "CX-5"
    assert nom_modele("C3 AIRCROSS") == "C3 Aircross"
    assert nom_modele("T-ROC") == "T-Roc"
    assert nom_modele("IX3") == "iX3"


def test_nombres():
    assert nombre("96,000") == 96.0
    assert nombre("150,86") == 150.86
    assert nombre("31000", int) == 31000
    assert nombre("") is None       # une case vide n'est pas 0
    assert nombre("   ") is None


def test_reparer_les_accents():
    assert reparer("220d CoupÃ©") == "220d Coupé"
    assert reparer("500e berline Ã©lectrique") == "500e berline électrique"
    assert reparer("Coupé") == "Coupé"                     # texte sain : inchange
    assert reparer("87kWhÂ ENGAGEÂ ") == "87kWh ENGAGE"


def test_base_apres_import(app, session_db):
    from app.models import Marque, Version
    assert session_db.query(Marque).count() == 37
    noms = {m.nom for m in session_db.query(Marque)}
    assert {"BMW", "MG", "Lamborghini", "Rolls-Royce"} <= noms
    assert not any("." in n for n in noms)
    assert session_db.query(Version).filter(Version.prix_neuf.is_(None)).count() == 0
    assert session_db.query(Version).filter(Version.description.like("%Ã%")).count() == 0


def test_co2_vide_devient_none(app, session_db):
    from app.models import Version
    assert session_db.query(Version).filter(Version.co2.is_(None)).count() >= 1


def test_relancer_ne_cree_pas_de_doublons(app, session_db):
    from app.models import Marque, Modele, Version
    avant = (session_db.query(Marque).count(), session_db.query(Modele).count(), session_db.query(Version).count())
    with contextlib.redirect_stdout(io.StringIO()):
        import_ademe.importer(EXTRAIT)
    apres = (session_db.query(Marque).count(), session_db.query(Modele).count(), session_db.query(Version).count())
    assert apres == avant


def test_lignes_identiques_importees_une_fois(app, session_db):
    import csv
    from app.models import Version
    with open(EXTRAIT, encoding="utf-8-sig", newline="") as f:
        lignes = list(csv.DictReader(f, delimiter=";"))
    distinctes = {tuple(l.values()) for l in lignes}
    assert len(distinctes) < len(lignes)  # l'extrait contient bien des copies exactes
    assert session_db.query(Version).count() == len(distinctes)
