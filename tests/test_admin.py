from datetime import date, timedelta

import pytest

URLS_ADMIN = ["/admin/", "/admin/essais", "/admin/annonces/nouvelle"]


@pytest.mark.parametrize("url", URLS_ADMIN)
def test_client_refuse(client_connecte, url):
    assert client_connecte.get(url).status_code == 403


def test_client_ne_peut_pas_changer_un_statut(client_connecte, session_db, vehicule_dispo):
    from app.models import Vehicule
    r = client_connecte.post(f"/admin/annonces/{vehicule_dispo}/statut", data={"statut": "vendu"})
    assert r.status_code == 403
    assert session_db.get(Vehicule, vehicule_dispo).statut == "disponible"


@pytest.mark.parametrize("url", URLS_ADMIN)
def test_anonyme_renvoye_vers_connexion(client, url):
    r = client.get(url)
    assert r.status_code == 302 and "/auth/connexion" in r.headers["Location"]


@pytest.mark.parametrize("url", URLS_ADMIN)
def test_concessionnaire_accepte(admin, url):
    assert admin.get(url).status_code == 200


def test_ajouter_puis_modifier_une_annonce(app, admin, session_db):
    from app.models import Vehicule, Version
    version = session_db.query(Version).first()
    avant = session_db.query(Vehicule).count()
    admin.post("/admin/annonces/nouvelle", data={"version_id": version.id, "annee": 2021, "kilometrage": 40000,
                                                 "couleur": "Noir", "prix": 12000, "statut": "disponible"})
    assert session_db.query(Vehicule).count() == avant + 1
    nouvelle = session_db.query(Vehicule).order_by(Vehicule.id.desc()).first()

    admin.post(f"/admin/annonces/{nouvelle.id}/modifier", data={"version_id": version.id, "annee": 2021,
                                                               "kilometrage": 41000, "couleur": "Noir",
                                                               "prix": 11500, "statut": "reserve"})
    session_db.expire_all()
    modifiee = session_db.get(Vehicule, nouvelle.id)
    assert (modifiee.prix, modifiee.statut) == (11500, "reserve")


def test_formulaire_invalide_refuse(admin, session_db):
    from app.models import Vehicule
    avant = session_db.query(Vehicule).count()
    r = admin.post("/admin/annonces/nouvelle", data={"version_id": 999999, "annee": "abc",
                                                     "kilometrage": -5, "couleur": "", "prix": 0})
    assert r.status_code == 200
    assert session_db.query(Vehicule).count() == avant


def test_vendu_disparait_du_catalogue_mais_reste_en_base(client, admin, session_db, vehicule_dispo):
    from app.models import Vehicule
    admin.post(f"/admin/annonces/{vehicule_dispo}/statut", data={"statut": "vendu"})
    assert session_db.get(Vehicule, vehicule_dispo).statut == "vendu"
    assert client.get(f"/vehicules/{vehicule_dispo}").status_code == 404
    html = client.get("/vehicules/?tri=recent").data.decode()
    assert f'href="/vehicules/{vehicule_dispo}"' not in html


def test_retirer_une_annonce(admin, session_db, vehicule_dispo):
    from app.models import Vehicule
    admin.post(f"/admin/annonces/{vehicule_dispo}/supprimer")
    assert session_db.get(Vehicule, vehicule_dispo) is None


def test_accepter_une_demande(client_connecte, admin, session_db, vehicule_dispo):
    from app.models import DemandeEssai
    demain = (date.today() + timedelta(days=2)).isoformat()
    client_connecte.post(f"/vehicules/{vehicule_dispo}/essai", data={"date": demain, "message": "Test admin"})
    demande = session_db.query(DemandeEssai).filter_by(vehicule_id=vehicule_dispo).one()
    assert "Test admin" in admin.get("/admin/essais").data.decode()
    admin.post(f"/admin/essais/{demande.id}", data={"statut": "acceptee"})
    assert "Acceptée" in client_connecte.get("/compte/essais").data.decode()
