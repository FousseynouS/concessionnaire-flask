import os

from flask import Flask, render_template

from app.models.base import chemin_db_par_defaut


def milliers(n):
    """12500 -> '12 500' (espace fine insecable)"""
    if n is None:
        return ""
    return f"{int(round(n)):,}".replace(",", " ")


def create_app():
    app = Flask(__name__, static_url_path="/static")
    # la cle qui signe le cookie de session : en vrai deploiement, elle vient d'une variable d'environnement
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "cle-de-developpement-a-changer")
    app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{chemin_db_par_defaut()}"

    app.add_template_filter(milliers)

    # les libelles des codes ADEME, disponibles dans tous les templates
    from app.models.Version import ENERGIES, CARROSSERIES
    app.jinja_env.globals.update(libelles_energies=ENERGIES, libelles_carrosseries=CARROSSERIES)

    from app.blueprints import index_bp, vehicules_bp, marques_bp, auth_bp, compte_bp, admin_bp
    app.register_blueprint(index_bp)
    app.register_blueprint(vehicules_bp, url_prefix="/vehicules")
    app.register_blueprint(marques_bp, url_prefix="/marques")
    app.register_blueprint(auth_bp, url_prefix="/auth")
    app.register_blueprint(compte_bp, url_prefix="/compte")
    app.register_blueprint(admin_bp, url_prefix="/admin")

    @app.errorhandler(403)
    def interdit(e):
        return render_template("erreur.html", code=403, texte="Cette page est réservée au concessionnaire.",
                               metadata={"title": "Accès refusé"}), 403

    @app.errorhandler(404)
    def introuvable(e):
        return render_template("erreur.html", code=404, texte="Cette page n'existe pas, ou le véhicule a été vendu.",
                               metadata={"title": "Page introuvable"}), 404

    return app
