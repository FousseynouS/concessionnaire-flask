import re

import pytest
from sqlalchemy import event
from sqlalchemy.engine import Engine


def total_affiche(reponse):
    m = re.search(r"(\d+) véhicules? correspond", reponse.data.decode())
    return int(m.group(1))


@pytest.mark.parametrize("url", ["/", "/vehicules/", "/marques/", "/credits", "/auth/connexion", "/auth/inscription"])
def test_pages_publiques(client, url):
    assert client.get(url).status_code == 200


def test_total_sans_filtre(client, session_db):
    from app.models import Vehicule
    attendu = session_db.query(Vehicule).filter(Vehicule.statut != "vendu").count()
    assert total_affiche(client.get("/vehicules/")) == attendu


def test_filtres_combines(client, session_db):
    from app.models import Vehicule, Version
    attendu = (session_db.query(Vehicule).join(Vehicule.version)
               .filter(Version.energie == "ESSENCE", Vehicule.prix <= 20000, Vehicule.statut != "vendu").count())
    assert total_affiche(client.get("/vehicules/?energie=ESSENCE&prix_max=20000")) == attendu


def test_filtre_marque(client, session_db):
    from app.models import Vehicule, Version, Modele, Marque
    bmw = session_db.query(Marque).filter_by(nom="BMW").one()
    attendu = (session_db.query(Vehicule).join(Vehicule.version).join(Version.modele)
               .filter(Modele.marque_id == bmw.id, Vehicule.statut != "vendu").count())
    assert total_affiche(client.get(f"/vehicules/?marque={bmw.id}")) == attendu


@pytest.mark.parametrize("params", ["prix_max=abc", "km_max=-x", "marque=zz", "page=abc", "page=0", "tri=n_importe"])
def test_valeur_absurde_ne_plante_pas(client, params):
    assert client.get(f"/vehicules/?{params}").status_code == 200


def test_valeur_absurde_ignoree(client):
    sans = total_affiche(client.get("/vehicules/"))
    assert total_affiche(client.get("/vehicules/?prix_max=abc")) == sans


def test_vingt_par_page_et_filtres_gardes(client):
    html = client.get("/vehicules/?km_max=500000").data.decode()
    assert html.count('class="card h-100"') == 20
    liens = re.findall(r'href="(/vehicules/\?[^"]*page=2[^"]*)"', html)
    assert liens and "km_max=500000" in liens[0]


def test_page_trop_grande_redirige(client):
    r = client.get("/vehicules/?page=999&energie=ESSENCE")
    assert r.status_code == 302
    assert "energie=ESSENCE" in r.headers["Location"]


def test_fiche(client, vehicule_dispo):
    assert client.get(f"/vehicules/{vehicule_dispo}").status_code == 200


def test_fiche_inexistante_404(client):
    assert client.get("/vehicules/999999").status_code == 404


def test_fiche_vendue_404(client, admin, vehicule_dispo):
    admin.post(f"/admin/annonces/{vehicule_dispo}/statut", data={"statut": "vendu"})
    assert client.get(f"/vehicules/{vehicule_dispo}").status_code == 404


def test_pas_de_requete_par_vehicule(client):
    """une page de 20 vehicules ne doit pas lire marque et modele vehicule par vehicule"""
    requetes = []

    def compter(conn, cursor, statement, *args):
        if statement.lstrip().upper().startswith("SELECT"):
            requetes.append(statement)

    event.listen(Engine, "before_cursor_execute", compter)
    try:
        client.get("/vehicules/")
    finally:
        event.remove(Engine, "before_cursor_execute", compter)
    assert len(requetes) <= 6
