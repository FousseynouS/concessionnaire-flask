from generer_annonces import prix_occasion


def test_decote_selon_age_et_kilometrage():
    assert prix_occasion(30000, 1, 10000) == 24600
    assert prix_occasion(30000, 3, 45000) == 15600


def test_decote_jamais_sous_10_pourcent():
    assert prix_occasion(30000, 8, 290000) == 3000


def test_decote_arrondie_a_la_centaine():
    assert prix_occasion(31234, 2, 20000) % 100 == 0


def test_jamais_au_dessus_du_prix_neuf():
    for age in range(0, 9):
        for km in (0, 10000, 100000, 250000):
            assert prix_occasion(40000, age, km) <= 40000


def test_annonces_generees(app, session_db):
    from app.models import Marque, Version, Vehicule, Modele
    assert session_db.query(Vehicule).count() >= 80
    trop_cher = (session_db.query(Vehicule).join(Vehicule.version)
                 .filter(Vehicule.prix > Version.prix_neuf).count())
    assert trop_cher == 0
    # toutes les marques ont au moins une annonce
    marques_avec_annonce = (session_db.query(Marque.id).join(Marque.modeles).join(Modele.versions)
                            .join(Version.vehicules).distinct().count())
    assert marques_avec_annonce == session_db.query(Marque).count()
