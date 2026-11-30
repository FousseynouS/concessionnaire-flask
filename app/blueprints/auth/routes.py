from flask import Blueprint, render_template, request, redirect, url_for, flash, session, g

from app.services.UtilisateurService import UtilisateurService

auth_bp = Blueprint('auth', __name__, template_folder='templates')


def cible_sure(cible):
    """n'accepte qu'un chemin du site : jamais de redirection vers un autre site"""
    if not cible or not cible.startswith("/") or cible.startswith("//"):
        return url_for("index.index")
    return cible


@auth_bp.before_app_request
def charger_utilisateur():
    """avant chaque requete de l'application : l'utilisateur connecte, ou None"""
    uid = session.get("utilisateur_id")
    g.utilisateur = UtilisateurService().getUtilisateur(uid) if uid else None


@auth_bp.route('/connexion', methods=["GET", "POST"])
def connexion():
    if request.method == "POST":
        u = UtilisateurService().verifier(request.form.get("email", ""), request.form.get("mdp", ""))
        if u is None:
            flash("E-mail ou mot de passe incorrect.", "danger")
        else:
            session.clear()
            session["utilisateur_id"] = u.id
            return redirect(cible_sure(request.args.get("next")))
    return render_template("connexion.html", metadata={"title": "Connexion"})


@auth_bp.route('/inscription', methods=["GET", "POST"])
def inscription():
    if request.method == "POST":
        email = request.form.get("email", "").strip()
        nom = request.form.get("nom", "").strip()
        mdp = request.form.get("mdp", "")
        if "@" not in email or not nom:
            flash("Indique un e-mail valide et ton nom.", "danger")
        elif len(mdp) < 8:
            flash("Le mot de passe doit faire au moins 8 caractères.", "danger")
        elif mdp != request.form.get("mdp2", ""):
            flash("Les deux mots de passe ne sont pas identiques.", "danger")
        else:
            uid = UtilisateurService().inscrire(email, mdp, nom)
            if uid is None:
                flash("Un compte existe déjà avec cet e-mail.", "danger")
            else:
                session.clear()
                session["utilisateur_id"] = uid
                flash("Compte créé, tu es connecté.", "success")
                return redirect(cible_sure(request.args.get("next")))
    return render_template("inscription.html", metadata={"title": "Créer un compte"})


@auth_bp.route('/deconnexion', methods=["GET"])
def deconnexion():
    session.clear()
    return redirect(url_for("index.index"))
