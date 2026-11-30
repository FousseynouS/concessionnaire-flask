"""Cherche une photo par modele sur Wikipedia, la telecharge et enregistre ses credits.

Lancement : .venv\\Scripts\\python photos_wikipedia.py           (telecharge)
            .venv\\Scripts\\python photos_wikipedia.py --essai   (cherche seulement, n'ecrit rien)
            .venv\\Scripts\\python photos_wikipedia.py --limite 3  (s'arrete apres 3 photos)

- Un seul passage : ensuite le site affiche les fichiers locaux, il n'appelle jamais Wikipedia.
- Seuls les modeles qui ont au moins une annonce sont traites : lancer generer_annonces.py avant.
- Un modele qui a deja sa photo est saute : on peut relancer sans tout retelecharger.
- corrections.json, rempli a la main, donne le bon titre d'article quand la recherche se trompe.
- Sans image trouvee, le modele garde l'image par defaut.
"""
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from html import unescape
from pathlib import Path

from sqlalchemy.orm import sessionmaker

from app.models.base import get_engine
from app.models import Modele, Version

RACINE = Path(__file__).parent
DOSSIER = RACINE / "app" / "static" / "img" / "modeles"
CORRECTIONS = RACINE / "corrections.json"
API = "https://{langue}.wikipedia.org/w/api.php"
LARGEUR = 800
PAUSE = 2.0  # secondes entre deux appels

# la politique de Wikimedia demande un User-Agent qui identifie le script et un moyen de contact
# https://foundation.wikimedia.org/wiki/Policy:Wikimedia_Foundation_User-Agent_Policy
USER_AGENT = "ConcessionnaireProjetEtudiant/1.0 (projet d'apprentissage Flask) Python-urllib"


def ouvrir(url, timeout=20):
    """ouvre l'adresse ; si le serveur demande de ralentir (429), attend puis reessaie"""
    for essai in range(5):
        requete = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        try:
            reponse = urllib.request.urlopen(requete, timeout=timeout)
            time.sleep(PAUSE)
            return reponse
        except urllib.error.HTTPError as e:
            if e.code != 429:
                raise
            attente = int(e.headers.get("Retry-After") or 30)
            print(f"    Wikipédia demande de ralentir : pause de {attente} s")
            time.sleep(attente)
    raise RuntimeError("Trop de refus de Wikipédia, relance le script plus tard.")


def appeler(params, langue="fr"):
    params = {**params, "format": "json", "formatversion": "2"}
    with ouvrir(API.format(langue=langue) + "?" + urllib.parse.urlencode(params)) as reponse:
        return json.load(reponse)


def chercher_article(recherche, titre_force=None):
    """renvoie (langue, titre de l'article, nom du fichier image) ; le fichier peut etre None.
    Une correction ecrite "en:Titre" va chercher l'article sur Wikipedia en anglais."""
    langue = "fr"
    if titre_force and titre_force.startswith("en:"):
        langue, titre_force = "en", titre_force[3:]
    params = {"action": "query", "prop": "pageimages", "piprop": "name", "redirects": "1"}
    if titre_force:
        params["titles"] = titre_force
    else:
        params.update({"generator": "search", "gsrsearch": recherche, "gsrlimit": "1"})
    pages = appeler(params, langue).get("query", {}).get("pages", [])
    if not pages or pages[0].get("missing"):
        return langue, None, None
    return langue, pages[0]["title"], pages[0].get("pageimage")


def texte_simple(html):
    """le champ Artist est du HTML : on garde le texte"""
    return re.sub(r"\s+", " ", unescape(re.sub(r"<[^>]+>", "", html or ""))).strip()


def infos_image(nom_fichier, langue="fr"):
    """adresse de la miniature, page du fichier, auteur et licence ; None pour une image non libre"""
    donnees = appeler({"action": "query", "titles": f"File:{nom_fichier}", "prop": "imageinfo",
                       "iiprop": "url|extmetadata", "iiurlwidth": str(LARGEUR)}, langue)
    pages = donnees.get("query", {}).get("pages", [])
    if not pages or "imageinfo" not in pages[0]:
        return None
    info = pages[0]["imageinfo"][0]
    meta = info.get("extmetadata", {})
    if "NonFree" in meta:  # image non libre (fair use), acceptee par Wikipedia en anglais seulement
        return None
    return {
        "url": info.get("thumburl") or info["url"],
        "source": info["descriptionurl"],
        "auteur": texte_simple(meta.get("Artist", {}).get("value")) or None,
        "licence": meta.get("LicenseShortName", {}).get("value"),
    }


def telecharger(url, destination):
    with ouvrir(url, timeout=30) as reponse:
        destination.write_bytes(reponse.read())


def nom_de_fichier(modele, url):
    extension = Path(urllib.parse.urlparse(url).path).suffix.lower() or ".jpg"
    base = re.sub(r"[^a-z0-9]+", "-", modele.nom_complet.lower()).strip("-")
    return f"{modele.id}-{base}{extension}"


def main(essai, limite=None):
    corrections = json.loads(CORRECTIONS.read_text(encoding="utf-8")) if CORRECTIONS.exists() else {}
    DOSSIER.mkdir(parents=True, exist_ok=True)
    Session = sessionmaker(bind=get_engine())

    trouvees, sans_photo, deja = 0, [], 0
    with Session() as session:
        # seulement les modeles qui ont au moins une annonce : les autres ne s'affichent nulle part
        modeles = (session.query(Modele).join(Modele.versions).join(Version.vehicules)
                   .distinct().all())
        print(f"Modèles avec au moins une annonce : {len(modeles)} sur {session.query(Modele).count()}")
        for modele in sorted(modeles, key=lambda m: m.nom_complet):
            if modele.photo:
                deja += 1
                continue
            if limite is not None and trouvees >= limite:
                break
            nom = modele.nom_complet
            langue, titre, fichier = chercher_article(nom, corrections.get(nom))
            if fichier and (fichier.lower().endswith(".svg") or "logo" in fichier.lower()):
                print(f"  logo ou dessin écarté : {nom}  ({fichier})")
                fichier = None
            if fichier is None:
                print(f"  sans image : {nom}  (article : {titre})")
                sans_photo.append(nom)
                continue
            infos = infos_image(fichier, langue)
            if infos is None or not infos["licence"]:
                print(f"  image non libre ou licence inconnue, ignorée : {nom}  ({fichier})")
                sans_photo.append(nom)
                continue
            print(f"  {nom}  ->  {langue}:{titre}  [{fichier}]  {infos['licence']}")
            if not essai:
                fichier_local = nom_de_fichier(modele, infos["url"])
                telecharger(infos["url"], DOSSIER / fichier_local)
                modele.photo = f"img/modeles/{fichier_local}"
                modele.photo_auteur = infos["auteur"]
                modele.photo_licence = infos["licence"]
                modele.photo_source = infos["source"]
                session.commit()  # apres chaque photo : une coupure ne perd rien
            trouvees += 1

    print()
    print(f"Modèles qui avaient déjà leur photo : {deja}")
    print(f"Photos {'trouvées (essai, rien téléchargé)' if essai else 'téléchargées'} : {trouvees}")
    print(f"Modèles sans photo : {len(sans_photo)}")
    for nom in sans_photo:
        print(f"  - {nom}")


if __name__ == "__main__":
    limite = int(sys.argv[sys.argv.index("--limite") + 1]) if "--limite" in sys.argv else None
    main(essai="--essai" in sys.argv, limite=limite)
