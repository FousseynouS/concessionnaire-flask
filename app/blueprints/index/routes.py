from flask import Blueprint, render_template

from app.services.VehiculeService import VehiculeService
from app.services.CatalogueService import CatalogueService

index_bp = Blueprint('index', __name__, template_folder='templates')


@index_bp.route('/', methods=["GET"])
def index():
    service = VehiculeService()
    return render_template("accueil.html",
                           nb_disponibles=service.compterDisponibles(),
                           derniers=service.derniers(),
                           prix_par_energie=service.prixMoyenParEnergie(),
                           metadata={"title": "Accueil", "pagename": "accueil"})


@index_bp.route('/credits', methods=["GET"])
def credits():
    return render_template("credits.html",
                           modeles=CatalogueService().modelesAvecPhoto(),
                           metadata={"title": "Crédits", "pagename": "credits"})
