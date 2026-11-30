import re
from datetime import date, timedelta

from conftest import MDP_CLIENT


def test_favori_deconnecte_puis_retour_sur_la_fiche(app, client, client_connecte, vehicule_dispo):
    # client_connecte garantit que le compte existe ; client, lui, est deconnecte
    r = client.post(f"/vehicules/{vehicule_dispo}/favori")
    assert r.status_code == 302 and "/auth/connexion" in r.headers["Location"]

    html = client.get(f"/vehicules/{vehicule_dispo}").data.decode()
    lien = re.search(r'href="(/auth/connexion\?next=[^"]+)"', html).group(1)
    r = client.post(lien, data={"email": "client@essai.test", "mdp": MDP_CLIENT})
    assert r.headers["Location"] == f"/vehicules/{vehicule_dispo}"


def test_redirection_externe_refusee(client, client_connecte):
    r = client.post("/auth/connexion?next=https://exemple.invalid/",
                    data={"email": "client@essai.test", "mdp": MDP_CLIENT})
    assert r.headers["Location"] == "/"


def test_mauvais_mot_de_passe(client, client_connecte):
    r = client.post("/auth/connexion", data={"email": "client@essai.test", "mdp": "faux"})
    assert r.status_code == 200
    assert "incorrect" in r.data.decode()


def test_mot_de_passe_hache(session_db, client_connecte):
    from app.models import Utilisateur
    u = session_db.query(Utilisateur).filter_by(email="client@essai.test").one()
    assert u.mdp_hash != MDP_CLIENT
    assert u.mdp_hash.startswith("scrypt:")


def test_email_deja_pris(client, client_connecte):
    r = client.post("/auth/inscription", data={"nom": "X", "email": "client@essai.test",
                                               "mdp": "12345678", "mdp2": "12345678"})
    assert "existe déjà" in r.data.decode()


def test_favori_ajoute_deux_fois_une_seule_ligne(app, client_connecte, session_db, vehicule_dispo):
    from app.models.associations import favoris
    from app.services.UtilisateurService import UtilisateurService
    client_connecte.post(f"/vehicules/{vehicule_dispo}/favori")
    with app.app_context():
        service = UtilisateurService()
        uid = service.udao.findByEmail("client@essai.test").id
        service.ajouterFavori(uid, vehicule_dispo)  # deuxieme ajout, directement
    lignes = session_db.execute(favoris.select().where(favoris.c.vehicule_id == vehicule_dispo)).fetchall()
    assert len(lignes) == 1
    assert "Retirer" in client_connecte.get("/compte/favoris").data.decode()


def test_essai_date_passee_refuse(client_connecte, session_db, vehicule_dispo):
    from app.models import DemandeEssai
    hier = (date.today() - timedelta(days=1)).isoformat()
    client_connecte.post(f"/vehicules/{vehicule_dispo}/essai", data={"date": hier})
    client_connecte.post(f"/vehicules/{vehicule_dispo}/essai", data={"date": "pas-une-date"})
    assert session_db.query(DemandeEssai).filter_by(vehicule_id=vehicule_dispo).count() == 0


def test_essai_vehicule_vendu_refuse(app, admin, vehicule_dispo):
    from app.services.EssaiService import EssaiService
    from app.services.UtilisateurService import UtilisateurService
    admin.post(f"/admin/annonces/{vehicule_dispo}/statut", data={"statut": "vendu"})
    demain = (date.today() + timedelta(days=1)).isoformat()
    with app.app_context():
        uid = UtilisateurService().udao.findByEmail("admin@essai.test").id
        ok, erreur = EssaiService().demander(uid, vehicule_dispo, demain, "")
    assert not ok and "plus en vente" in erreur


def test_essai_valide(client_connecte, session_db, vehicule_dispo):
    from app.models import DemandeEssai
    demain = (date.today() + timedelta(days=1)).isoformat()
    client_connecte.post(f"/vehicules/{vehicule_dispo}/essai", data={"date": demain, "message": "Samedi"})
    assert session_db.query(DemandeEssai).filter_by(vehicule_id=vehicule_dispo).count() == 1
    assert "Nouvelle" in client_connecte.get("/compte/essais").data.decode()


def test_compte_reserve_aux_connectes(client):
    for url in ["/compte/favoris", "/compte/essais"]:
        r = client.get(url)
        assert r.status_code == 302 and "/auth/connexion" in r.headers["Location"]
