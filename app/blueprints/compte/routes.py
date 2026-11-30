from flask import Blueprint, render_template, redirect, url_for, request, flash, g

from app.services.UtilisateurService import UtilisateurService
from app.services.EssaiService import EssaiService

compte_bp = Blueprint('compte', __name__, template_folder='templates')


@compte_bp.before_request
def exiger_connexion():
    """toutes les pages du compte sont reservees aux utilisateurs connectes"""
    if g.utilisateur is None:
        return redirect(url_for("auth.connexion", next=request.path))


@compte_bp.route('/favoris', methods=["GET"])
def favoris():
    return render_template("favoris.html", vehicules=UtilisateurService().favoris(g.utilisateur.id),
                           metadata={"title": "Mes favoris", "pagename": "favoris"})


@compte_bp.route('/favoris/<int:vehicule_id>/retirer', methods=["POST"])
def retirer_favori(vehicule_id):
    if UtilisateurService().retirerFavori(g.utilisateur.id, vehicule_id):
        flash("Retiré de tes favoris.", "secondary")
    return redirect(url_for("compte.favoris"))


@compte_bp.route('/essais', methods=["GET"])
def essais():
    return render_template("essais.html", demandes=EssaiService().parUtilisateur(g.utilisateur.id),
                           metadata={"title": "Mes demandes d'essai", "pagename": "essais"})
