from werkzeug.security import generate_password_hash, check_password_hash

from app.models.UtilisateurDAO import UtilisateurSqliteORM
from app.services.config import db_uri_config


class UtilisateurService:

    def __init__(self, db_uri=None):
        self.udao = UtilisateurSqliteORM(db_uri or db_uri_config())

    def getUtilisateur(self, utilisateur_id):
        return self.udao.findById(utilisateur_id)

    def inscrire(self, email, mot_de_passe, nom):
        """renvoie l'id du nouveau client, ou None si l'e-mail est deja pris"""
        email = email.strip().lower()
        if self.udao.findByEmail(email):
            return None
        return self.udao.creer(email, generate_password_hash(mot_de_passe), nom.strip(), "client")

    def verifier(self, email, mot_de_passe):
        u = self.udao.findByEmail(email.strip().lower())
        if u is None or not check_password_hash(u.mdp_hash, mot_de_passe):
            return None
        return u

    def favoris(self, utilisateur_id):
        return self.udao.favoris(utilisateur_id)

    def estFavori(self, utilisateur_id, vehicule_id):
        return vehicule_id in self.udao.idsFavoris(utilisateur_id)

    def ajouterFavori(self, utilisateur_id, vehicule_id):
        return self.udao.ajouterFavori(utilisateur_id, vehicule_id)

    def retirerFavori(self, utilisateur_id, vehicule_id):
        return self.udao.retirerFavori(utilisateur_id, vehicule_id)
