from functools import wraps

from flask import g, redirect, request, url_for, abort


def connexion_requise(vue):
    """deconnecte : renvoie vers la connexion, qui ramenera ici ensuite"""
    @wraps(vue)
    def vue_protegee(*args, **kwargs):
        if g.utilisateur is None:
            return redirect(url_for("auth.connexion", next=request.path))
        return vue(*args, **kwargs)
    return vue_protegee


def concessionnaire_requis(vue):
    """en plus d'etre connecte, il faut le role concessionnaire ; un client recoit une 403"""
    @wraps(vue)
    def vue_protegee(*args, **kwargs):
        if g.utilisateur is None:
            return redirect(url_for("auth.connexion", next=request.path))
        if not g.utilisateur.est_concessionnaire:
            abort(403)
        return vue(*args, **kwargs)
    return vue_protegee
