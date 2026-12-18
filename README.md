# Gestion universitaire, projet final CIN202

**Étudiant :** Ednor Désir  
**Établissement :** Université Quisqueya  
**Cours :** Programmation Web II, développement côté serveur  
**Projet :** Application Django de gestion des étudiants, des programmes, des cours et des inscriptions.

## Liens

- Application déployée : https://ednord.pythonanywhere.com/
- Dépôt GitHub : https://github.com/ednor/gestion-etudiants-final
- Administration : https://ednord.pythonanywhere.com/admin/

## Présentation

L'application permet à un gestionnaire de gérer les étudiants et les cours et à un étudiant connecté de consulter sa fiche, parcourir les cours et gérer ses propres inscriptions. Les inscriptions sont soumises à des règles de capacité et d'unicité.

Elle prolonge un exercice CRUD précédent, dans un **nouveau dépôt indépendant**. Le projet initial remis n'a pas été modifié.

## Technologies

- Python 3.13 sur PythonAnywhere, environnement local distinct.
- Django 6.1.3.
- SQLite.
- HTML, templates Django et Bootstrap 5.3.3 (CDN).
- Déploiement WSGI sur PythonAnywhere.

Les versions exactes des dépendances Python se trouvent dans `requirements.txt`.

## Architecture et modèles

Le projet Django `gestion_etudiants` fournit les paramètres, les routes racines et l'entrée WSGI. L'application `etudiants` contient les modèles, formulaires, vues, routes, migrations, tests, templates et la commande de chargement des données.

Les **quatre modèles métier** sont :

| Modèle | Rôle et relations |
| --- | --- |
| `Programme` | Filière universitaire, nom unique et description facultative. |
| `Etudiant` | Identité, date d'inscription, programme et compte utilisateur facultatif (`OneToOneField`). |
| `Cours` | Code unique, titre, capacité positive et appartenance à un programme (`ForeignKey`). |
| `Inscription` | Association entre un étudiant et un cours, avec date d'inscription et unicité du couple étudiant/cours. |

La relation **plusieurs-à-plusieurs** entre étudiants et cours est réalisée par le modèle intermédiaire `Inscription`. Le champ texte historique `Etudiant.programme` est conservé pour compatibilité avec le précédent projet ; `programme_reference` fournit la relation structurée au modèle `Programme`.

## Fonctionnalités

- CRUD complet des étudiants pour le gestionnaire.
- CRUD complet des cours pour le gestionnaire.
- Catalogue des cours avec recherche côté serveur sur code, titre ou programme et pagination de **5 cours par page**.
- Connexion, déconnexion et interface adaptée au rôle.
- Consultation de sa propre fiche pour l'étudiant.
- Inscription et annulation de ses propres inscriptions, avec requêtes POST protégées par CSRF.
- Refus de consultation d'une autre fiche et refus des opérations de gestion pour un compte étudiant.
- Administration Django configurée avec colonnes, recherche et filtres.
- Messages de retour après les actions.
- Pages personnalisées 404 et 500.

### Règles métier

Une inscription est refusée lorsqu'un étudiant est déjà inscrit au cours ou lorsque le nombre de places disponibles est nul. L'unicité est aussi matérialisée par une contrainte de base de données. La validation est invoquée par `full_clean()` lors de `Inscription.save()`.

**Limite connue :** avec SQLite, la validation de capacité n'est pas une garantie absolue en présence d'inscriptions concurrentes. Les opérations en masse qui évitent `save()` ne bénéficient pas de cette validation. Ce projet constitue une démonstration pédagogique et non un système d'inscription à forte charge.

## Routes principales

| URL | Usage |
| --- | --- |
| `/` | Liste des étudiants, gestionnaire seulement. |
| `/connexion/` | Connexion. |
| `/deconnexion/` | Déconnexion par POST. |
| `/mon-profil/` | Fiche personnelle de l'étudiant. |
| `/etudiant/creer/` | Création d'un étudiant, gestionnaire. |
| `/etudiant/<id>/` | Fiche d'un étudiant, avec contrôle d'accès. |
| `/etudiant/<id>/modifier/` | Modification, gestionnaire. |
| `/etudiant/<id>/supprimer/` | Suppression après confirmation, gestionnaire. |
| `/cours/` | Liste, recherche et pagination. |
| `/cours/creer/` | Création d'un cours, gestionnaire. |
| `/cours/<id>/` | Détails d'un cours. |
| `/cours/<id>/modifier/` | Modification, gestionnaire. |
| `/cours/<id>/supprimer/` | Suppression après confirmation, gestionnaire. |
| `/mes-inscriptions/` | Inscriptions de l'utilisateur étudiant. |
| `/cours/<id>/inscrire/` | Inscription par POST. |
| `/inscription/<id>/annuler/` | Annulation par POST, limitée au propriétaire. |
| `/admin/` | Administration Django, pour comptes habilités. |

Les segments `<id>` désignent des identifiants numériques, pas des noms d'utilisateur.

## Installation locale (Windows, Git Bash)

```bash
git clone https://github.com/ednor/gestion-etudiants-final.git
cd gestion-etudiants-final
python -m venv .venv
source .venv/Scripts/activate
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py charger_demo
python manage.py createsuperuser
python manage.py runserver
```

Ouvrir http://127.0.0.1:8000/connexion/ . Les utilisateurs étudiants se créent dans Django Admin, puis doivent être associés à leur fiche `Etudiant`. La commande `charger_demo` crée des données métier, **pas** les comptes et les mots de passe de démonstration.

Pour charger les fichiers statiques en vue d'un déploiement :

```bash
python manage.py collectstatic --noinput
```

## Configuration et sécurité

`DJANGO_SECRET_KEY`, `DJANGO_DEBUG` et `DJANGO_ALLOWED_HOSTS` sont lus depuis les variables d'environnement. En production, une clé persistante doit être définie et `DJANGO_DEBUG=False`. Les clés et les mots de passe ne sont pas versionnés. Les fichiers `.env`, `db.sqlite3`, `.venv` et `staticfiles` sont exclus par `.gitignore`.

La configuration PythonAnywhere se trouve en partie dans son tableau de bord et son fichier WSGI, hors dépôt. Elle pointe sur le code et l'environnement virtuel, fournit les variables d'environnement et publie `/static/` depuis le dossier `staticfiles`.

La redirection HTTPS est prise en charge dans le tableau de bord PythonAnywhere. HSTS et la redirection Django sont volontairement désactivés dans cette version et doivent être réévalués pour une exploitation durable. Aucun service d'envoi de courriels n'est configuré en production.

## Tests

```bash
python manage.py check
python manage.py test etudiants
```

**Dernière exécution locale rapportée : 17 tests, résultat `OK`.** Voir `TESTS.md` pour la stratégie, les scénarios couverts et les limites. Les tests utilisent une base temporaire et ne modifient pas les données de production.

## Démonstration

La commande `python manage.py charger_demo` crée 4 programmes, 11 cours et 3 fiches étudiants sans dupliquer les objets portant déjà les mêmes identifiants métier. La création et l'association des comptes de démonstration restent manuelles. Les identifiants d'accès à remettre au correcteur sont communiqués **dans le document privé de remise**, jamais dans ce dépôt public.

## Usage d'IA

Une assistance de ChatGPT (OpenAI) a été utilisée pour proposer et expliquer du code Django, préparer des tests et participer à la documentation. Les outils et le processus d'acceptation ou de rejet sont précisés dans `IA.md`. Les limites techniques et les vérifications de l'auteur sont déclarées sans prétendre que l'application a subi des tests de charge ou un audit de sécurité professionnel.
