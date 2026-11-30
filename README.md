# Concessionnaire en ligne

Site d'un concessionnaire de véhicules d'occasion, en Flask : catalogue filtrable et paginé, fiche par véhicule, comptes clients avec favoris et demandes d'essai, espace réservé au concessionnaire.

Les modèles et leurs caractéristiques viennent des données publiques de l'ADEME (jeu « Car Labelling »), les photos de Wikipédia. Les annonces d'occasion sont fictives : un script les génère à partir des versions réelles.

Projet d'apprentissage réalisé avec l'aide de Claude Code (assistant IA d'Anthropic).

## Stack

- Python 3.14, Flask 3.1
- SQLAlchemy 2.1 en approche déclarative, SQLite
- Architecture en couches : blueprints, services, DAO, modèles
- Bootstrap 5.3

## Installer et lancer

```
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
```

Télécharger le CSV de l'ADEME dans `data/` (il n'est pas dans le dépôt, il est mis à jour deux fois par an) :
https://data.ademe.fr/data-fair/api/v1/datasets/ademe-car-labelling/raw, enregistré sous `data/ademe-car-labelling.csv`.

Puis, dans l'ordre :

```
.venv\Scripts\python import_ademe.py
.venv\Scripts\python generer_annonces.py
.venv\Scripts\python photos_wikipedia.py
.venv\Scripts\python creer_concessionnaire.py adresse@exemple.fr "Nom du garage"
.venv\Scripts\python main.py
```

Le site tourne sur http://localhost:8000. La base est créée dans `app/concessionnaire.db`. Pour travailler sur une autre base sans toucher celle-ci, définir la variable `CONCESSIONNAIRE_DB` avec le chemin d'un autre fichier.

## Tests

```
.venv\Scripts\python -m pytest
```

60 tests, sur une base temporaire remplie à partir de `tests/donnees/ademe-extrait.csv` (44 lignes du fichier ADEME : une par marque, des accents abîmés, une voiture sans CO2, des lignes en double). Ils ne touchent pas la vraie base et n'ont pas besoin du CSV complet.

| Fichier | Ce qui est vérifié |
|---|---|
| `test_import.py` | noms de marque et de modèle, nombres à virgule, case vide = `None`, réparation des accents, pas de doublon à la relance |
| `test_annonces.py` | règle de décote, jamais au-dessus du prix neuf, toutes les marques représentées |
| `test_catalogue.py` | filtres combinés, valeurs absurdes ignorées, 20 par page, filtres gardés en changeant de page, 404 pour un véhicule absent ou vendu, pas de requête par véhicule |
| `test_comptes.py` | retour sur la fiche après connexion, redirection externe refusée, mot de passe haché, favori en double, demandes d'essai refusées (date passée, véhicule vendu) |
| `test_admin.py` | 403 pour un client, connexion exigée pour un anonyme, ajout, modification, vente et retrait d'une annonce, réponse à une demande d'essai |

## Pages

| Adresse | Contenu |
|---|---|
| `/` | nombre de véhicules disponibles, les 6 derniers mis en ligne, prix moyen par énergie |
| `/vehicules` | catalogue : filtres combinés (marque, énergie, carrosserie, prix et kilométrage maximum), tri, 20 par page |
| `/vehicules/42` | fiche : photo et crédits, caractéristiques, autres véhicules du même modèle, favori et demande d'essai |
| `/marques` | chaque marque avec son nombre de véhicules disponibles, lien vers le catalogue filtré |
| `/credits` | source des données et crédits de chaque photo |
| `/compte/favoris`, `/compte/essais` | espace client |
| `/admin`, `/admin/essais` | espace concessionnaire : annonces et demandes d'essai |

## Structure

```
main.py                     lance l'application
import_ademe.py             CSV ADEME -> marques, modèles, versions
generer_annonces.py         versions -> annonces d'occasion
photos_wikipedia.py         une photo et ses crédits par modèle
creer_concessionnaire.py    le compte concessionnaire
corrections.json            titres d'articles corrigés à la main pour les photos
app/
  __init__.py               create_app()
  models/                   modèles SQLAlchemy, base.py, associations.py, DAO
  services/                 la logique, appelée par les routes
  blueprints/               index, vehicules, marques, auth, compte, admin
  templates/                layout, navigation, carte de véhicule
  static/                   CSS, image par défaut, photos téléchargées
```

Une route ne touche jamais la base elle-même : elle appelle un service, qui appelle un DAO. Seul le DAO ouvre et ferme les sessions SQLAlchemy.

## Choix sur les données

**Versions.** Le fichier du 14/10/2026 compte 3 604 lignes, mais 1 295 sont des copies exactes d'autres lignes, sur les 52 colonnes. Sur les colonnes gardées (description, énergie, carrosserie, gamme, boîte, puissance fiscale, puissance, poids, CO2, prix neuf), il reste 882 versions distinctes : c'est ce que l'import enregistre. Relancer l'import ne crée pas de doublons, parce que le script charge d'abord les versions déjà en base et saute celles qui existent.

**Marques.** Une table de correspondance corrige les noms abîmés (`B.M.W.` devient `BMW`, `LAMBORGHIN` devient `Lamborghini`, `ROLLS ROYC` devient `Rolls-Royce`). Les autres passent en casse normale.

**Accents abîmés.** Dans le fichier, 317 descriptions ont leurs accents encodés deux fois : « Coupé » y est écrit « CoupÃ© ». La fonction `reparer()` de l'import refait le chemin à l'envers (les caractères redeviennent leurs octets d'origine, relus en UTF-8) et laisse intact un texte qui n'était pas abîmé.

**Codes ADEME.** La base garde les codes tels quels (`ESS+ELEC HNR`), parce que les filtres travaillent dessus. La traduction pour le client (« Hybride essence ») est faite une seule fois, dans le modèle `Version`.

**Valeurs vides.** Une case vide devient `None`, pas 0 : une voiture électrique n'a pas de CO2 à l'échappement, ce n'est pas la même chose qu'un CO2 nul mesuré.

## Génération des annonces

Tirage équilibré : BMW représente plus d'un tiers des lignes ADEME. Le script tire d'abord une marque (même chance pour toutes), puis un modèle de cette marque, puis une version. Chaque marque reçoit d'abord une annonce.

Décote : `prix = prix neuf × 0,85^âge × (1 − km / 300 000)`, jamais moins de 10 % du prix neuf, arrondi à la centaine. Le prix demandé ne dépasse donc jamais le prix neuf.

## Photos et licences

Le script ne cherche une photo que pour les modèles qui ont au moins une annonce (116 sur 178 avec les 300 annonces générées) : les autres ne s'affichent nulle part. Les photos sont téléchargées une seule fois dans `app/static/img/modeles/` : le site n'appelle jamais Wikipédia pendant l'affichage. C'est plus rapide, ça ne dépend pas de la disponibilité de Wikipédia, et ça respecte ses limites d'appels.

Elles sont sous licence libre (souvent CC BY-SA) : l'auteur, la licence et le lien vers la page d'origine sont enregistrés pour chaque photo, et affichés sous la photo de la fiche et sur la page `/credits`. Quand la recherche trouve le mauvais article, `corrections.json` donne le bon titre ; un titre écrit `en:Titre` va chercher l'article sur Wikipédia en anglais, quand la version française n'a pas d'image récente. Les images non libres (« fair use », acceptées sur Wikipédia en anglais) sont écartées, tout comme les logos et les dessins SVG. Un modèle sans photo garde une image par défaut.

## Sécurité

- Mots de passe hachés avec `werkzeug.security` (scrypt).
- Pages client protégées par un décorateur et par `before_request` ; pages concessionnaire par un second décorateur qui vérifie le rôle, y compris quand l'adresse est tapée à la main (réponse 403).
- Après la connexion, la redirection vers `next` n'accepte qu'un chemin du site.
- Le compte concessionnaire est créé par un script, jamais par le formulaire d'inscription.

Limites connues : pas de protection CSRF sur les formulaires, et la clé secrète par défaut est une clé de développement (à remplacer par la variable `SECRET_KEY` pour une mise en ligne).

## Pistes d'amélioration

Limites constatées sur cette version, et ce qu'il faudrait faire.

**Photos**
- Une photo par modèle, pas par génération ni par version : une annonce de 2019 peut montrer la génération 2024, ou un cabriolet une berline. Il faudrait une photo par génération, ou laisser le concessionnaire envoyer les vraies photos de chaque véhicule.
- La recherche Wikipédia se trompe souvent (numéros BMW, anciennes générations, logos). `corrections.json` se remplit à la main : un modèle ajouté par une nouvelle version du fichier ADEME peut tomber sur la mauvaise voiture sans que personne ne le voie.
- Certains articles n'ont pas d'image principale : ces modèles gardent l'image par défaut.
- Le script fait deux appels par modèle et Wikipédia le ralentit (réponses 429). L'API accepte 50 titres par appel : regrouper les demandes diviserait le temps par 20 environ.

**Données**
- Les annonces associent une année d'occasion (2018 à 2025) à une version du catalogue 2026 : une voiture de 2018 peut avoir un équipement qui n'existait pas encore. Il faudrait les catalogues ADEME des années précédentes.
- L'import ajoute ce qui manque mais ne retire rien : un modèle sorti du catalogue reste en base.
- L'anti-doublon de l'import se fait en Python. Une contrainte d'unicité en base serait plus sûre, mais SQLite considère deux valeurs vides comme différentes, ce qui la rend inopérante sur les colonnes souvent vides (CO2).

**Site**
- Pas de protection CSRF sur les formulaires (Flask-WTF la donne).
- Pas de recherche par texte dans le catalogue, seulement des listes de filtres.
- L'espace concessionnaire affiche toutes les annonces sur une page, et la liste des versions compte 882 entrées : il faudrait paginer, et choisir la marque puis le modèle avant la version.
- Pas de mot de passe oublié, pas d'e-mail quand une demande d'essai est acceptée ou refusée.
- Le rendu sur téléphone n'a pas été vérifié page par page.

**Projet**
- Les tests couvrent les pages et les règles, pas le script des photos (il dépend du réseau) : il faudrait simuler les réponses de Wikipédia.
- Une API JSON en lecture : `/api/vehicules` avec les mêmes filtres, et `/api/vehicules/42`.
- Un comparateur de deux véhicules.
- Une mise en ligne, avec la clé secrète dans une variable d'environnement.

## Données et licences

- Données : ADEME, « Car Labelling », licence ouverte Etalab 2.0.
- Photos : Wikimedia Commons, licences indiquées photo par photo sur `/credits`.
