from datetime import date

from flask import Blueprint, render_template, request, redirect, url_for, abort, flash

from app.models.Vehicule import STATUTS
from app.services.VehiculeService import VehiculeService
from app.services.CatalogueService import CatalogueService
from app.services.EssaiService import EssaiService
from app.blueprints.auth.decorateurs import concessionnaire_requis

admin_bp = Blueprint('admin', __name__, template_folder='templates')

COULEURS = ["Blanc", "Noir", "Gris", "Argent", "Bleu", "Rouge", "Vert", "Beige", "Autre"]


def lire_formulaire():
    """renvoie (valeurs, erreurs) a partir du formulaire d'annonce"""
    f = request.form
    erreurs = []
    valeurs = {
        "version_id": f.get("version_id", type=int),
        "annee": f.get("annee", type=int),
        "kilometrage": f.get("kilometrage", type=int),
        "couleur": f.get("couleur", "").strip(),
        "prix": f.get("prix", type=int),
        "statut": f.get("statut", "disponible"),
    }
    if valeurs["version_id"] is None or not CatalogueService().versionExiste(valeurs["version_id"]):
        erreurs.append("Choisis une version dans la liste.")
    if valeurs["annee"] is None or not 1990 <= valeurs["annee"] <= date.today().year:
        erreurs.append(f"L'année doit être comprise entre 1990 et {date.today().year}.")
    if valeurs["kilometrage"] is None or valeurs["kilometrage"] < 0:
        erreurs.append("Le kilométrage doit être un nombre positif.")
    if valeurs["prix"] is None or valeurs["prix"] <= 0:
        erreurs.append("Le prix doit être un nombre positif.")
    if not valeurs["couleur"]:
        erreurs.append("Indique la couleur.")
    if valeurs["statut"] not in STATUTS:
        erreurs.append("Statut inconnu.")
    return valeurs, erreurs


def afficher_formulaire(titre, valeurs):
    return render_template("admin_annonce.html", titre=titre, valeurs=valeurs,
                           versions=CatalogueService().versions(), couleurs=COULEURS, statuts=STATUTS,
                           metadata={"title": titre, "pagename": "admin"})


@admin_bp.route('/', methods=["GET"])
@concessionnaire_requis
def annonces():
    return render_template("admin_annonces.html", vehicules=VehiculeService().getTous(), statuts=STATUTS,
                           metadata={"title": "Annonces", "pagename": "admin"})


@admin_bp.route('/annonces/nouvelle', methods=["GET", "POST"])
@concessionnaire_requis
def nouvelle():
    if request.method == "POST":
        valeurs, erreurs = lire_formulaire()
        if not erreurs:
            vid = VehiculeService().creer(valeurs)
            flash(f"Annonce n° {vid} ajoutée.", "success")
            return redirect(url_for("admin.annonces"))
        for e in erreurs:
            flash(e, "danger")
        return afficher_formulaire("Nouvelle annonce", valeurs)
    return afficher_formulaire("Nouvelle annonce", {"statut": "disponible"})


@admin_bp.route('/annonces/<int:vehicule_id>/modifier', methods=["GET", "POST"])
@concessionnaire_requis
def modifier(vehicule_id):
    service = VehiculeService()
    vehicule = service.getVehicule(vehicule_id)
    if vehicule is None:
        abort(404)
    if request.method == "POST":
        valeurs, erreurs = lire_formulaire()
        if not erreurs:
            service.modifier(vehicule_id, valeurs)
            flash(f"Annonce n° {vehicule_id} modifiée.", "success")
            return redirect(url_for("admin.annonces"))
        for e in erreurs:
            flash(e, "danger")
        return afficher_formulaire(f"Modifier l'annonce n° {vehicule_id}", valeurs)
    return afficher_formulaire(f"Modifier l'annonce n° {vehicule_id}", vehicule.to_dict())


@admin_bp.route('/annonces/<int:vehicule_id>/statut', methods=["POST"])
@concessionnaire_requis
def statut(vehicule_id):
    if not VehiculeService().changerStatut(vehicule_id, request.form.get("statut")):
        abort(404)
    return redirect(url_for("admin.annonces"))


@admin_bp.route('/annonces/<int:vehicule_id>/supprimer', methods=["POST"])
@concessionnaire_requis
def supprimer(vehicule_id):
    if not VehiculeService().supprimer(vehicule_id):
        abort(404)
    flash(f"Annonce n° {vehicule_id} retirée.", "secondary")
    return redirect(url_for("admin.annonces"))


@admin_bp.route('/essais', methods=["GET"])
@concessionnaire_requis
def essais():
    return render_template("admin_essais.html", demandes=EssaiService().toutes(),
                           metadata={"title": "Demandes d'essai", "pagename": "admin_essais"})


@admin_bp.route('/essais/<int:demande_id>', methods=["POST"])
@concessionnaire_requis
def repondre(demande_id):
    if not EssaiService().repondre(demande_id, request.form.get("statut")):
        abort(404)
    return redirect(url_for("admin.essais"))
