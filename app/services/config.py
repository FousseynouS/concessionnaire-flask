from flask import current_app


def db_uri_config():
    """l'adresse de la base posee dans create_app() ; None hors de Flask (scripts)"""
    try:
        return current_app.config.get("SQLALCHEMY_DATABASE_URI")
    except RuntimeError:
        return None
