from datetime import date

from flask import Blueprint, render_template, request, redirect, url_for, abort, flash, g

from app.services.VehiculeService import VehiculeService
from app.services.CatalogueService import CatalogueService
from app.services.UtilisateurService import UtilisateurService
from app.services.EssaiService import EssaiService
from app.blueprints.auth.decorateurs import connexion_requise

vehicules_bp = Blueprint('vehicules', __name__, template_folder='templates')

TRIS = {"recent": "Plus récents", "prix": "Prix croissant", "prix_desc": "Prix décroissant", "km": "Kilométrage"}


@vehicules_bp.route('/', methods=["GET"])
def liste():
    # type=int : une valeur absurde (?prix_max=abc) devient None, le filtre est ignore
    filtres = {
        "marque": request.args.get("marque", type=int),
        "energie": request.args.get("energie", "").strip(),
        "carrosserie": request.args.get("carrosserie", "").strip(),
        "prix_max": request.args.get("prix_max", type=int),
        "km_max": request.args.get("km_max", type=int),
    }
    tri = request.args.get("tri", "recent")
    if tri not in TRIS:
        tri = "recent"
    page = max(request.args.get("page", 1, type=int), 1)

    vehicules, total, nb_pages = VehiculeService().rechercher(filtres, tri, page)

    # les parametres a garder dans les liens de pagination : les filtres remplis et le tri
    params = {k: v for k, v in filtres.items() if v not in (None, "")}
    params["tri"] = tri
    if page > nb_pages:
        return redirect(url_for("vehicules.liste", **params, page=nb_pages))

    return render_template("catalogue.html", vehicules=vehicules, total=total, page=page,
                           nb_pages=nb_pages, filtres=filtres, tri=tri, tris=TRIS, params=params,
                           listes=CatalogueService().listesDesFiltres(),
                           metadata={"title": "Véhicules", "pagename": "vehicules"})


@vehicules_bp.route('/<int:vehicule_id>', methods=["GET"])
def fiche(vehicule_id):
    service = VehiculeService()
    vehicule = service.getVehiculeEnVente(vehicule_id)
    if vehicule is None:
        abort(404)
    favori = g.utilisateur is not None and UtilisateurService().estFavori(g.utilisateur.id, vehicule_id)
    return render_template("fiche.html", v=vehicule, autres=service.autresDuModele(vehicule), favori=favori,
                           aujourdhui=date.today().isoformat(),
                           metadata={"title": vehicule.version.modele.nom_complet, "pagename": "vehicules"})


@vehicules_bp.route('/<int:vehicule_id>/favori', methods=["POST"])
@connexion_requise
def basculer_favori(vehicule_id):
    if VehiculeService().getVehiculeEnVente(vehicule_id) is None:
        abort(404)
    service = UtilisateurService()
    if service.estFavori(g.utilisateur.id, vehicule_id):
        service.retirerFavori(g.utilisateur.id, vehicule_id)
        flash("Retiré de tes favoris.", "secondary")
    else:
        service.ajouterFavori(g.utilisateur.id, vehicule_id)
        flash("Ajouté à tes favoris.", "success")
    return redirect(url_for("vehicules.fiche", vehicule_id=vehicule_id))


@vehicules_bp.route('/<int:vehicule_id>/essai', methods=["POST"])
@connexion_requise
def demander_essai(vehicule_id):
    ok, erreur = EssaiService().demander(g.utilisateur.id, vehicule_id,
                                         request.form.get("date"), request.form.get("message"))
    if ok:
        flash("Demande d'essai envoyée. Tu peux suivre sa réponse dans « Mes essais ».", "success")
    else:
        flash(erreur, "danger")
    return redirect(url_for("vehicules.fiche", vehicule_id=vehicule_id))
