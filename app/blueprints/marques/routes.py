from flask import Blueprint, render_template

from app.services.CatalogueService import CatalogueService

marques_bp = Blueprint('marques', __name__, template_folder='templates')


@marques_bp.route('/', methods=["GET"])
def liste():
    return render_template("marques.html", marques=CatalogueService().marquesAvecNbDisponibles(),
                           metadata={"title": "Marques", "pagename": "marques"})
