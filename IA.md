# Déclaration d'utilisation de l'intelligence artificielle

**Projet :** Gestion universitaire, examen final CIN202  
**Étudiant :** Ednor Désir  
**Outil utilisé :** ChatGPT, OpenAI.

## Usages

ChatGPT a servi d'assistance pédagogique et technique lors de l'extension d'un projet Django CRUD existant : conception des modèles et relations, propositions de vues et templates complets, règles de validation, autorisations par rôle, préparation de tests et rédaction de documentation. Il a également servi à expliquer les erreurs rencontrées et les commandes à exécuter dans VS Code ou PythonAnywhere.

Les extraits de code suggérés par l'assistant ont été intégrés et vérifiés progressivement dans le projet. L'utilisation de cet outil est déclarée ici et le code proposé a été relu et adapté dans le cadre du travail de session.

## Trois requêtes représentatives (reformulées)

1. « Prolongeons le projet Django `gestion-etudiants-django` en créant une copie indépendante, avec trois modèles supplémentaires, des relations et un parcours d'inscription. »
2. « Donne le code intégral de `etudiants/models.py` et applique une validation qui interdit les inscriptions en double et les dépassements de capacité. »
3. « Préparons les vues de connexion, les deux rôles, les refus 403 et des tests automatisés, puis un déploiement sur PythonAnywhere avec SQLite. »

## Propositions retenues

- Conserver le modèle `Etudiant` existant et ajouter `Programme`, `Cours` et `Inscription`.
- Créer une relation plusieurs-à-plusieurs explicite via le modèle intermédiaire `Inscription`.
- Utiliser les mécanismes natifs de Django pour les formulaires, sessions, permissions, messages et tests.
- Protéger les opérations de création et d'annulation d'inscription par POST et CSRF.
- Séparer le nouveau projet final du dépôt précédemment remis.
- Utiliser SQLite et PythonAnywhere avec une clé secrète hors dépôt, un environnement virtuel et un fichier WSGI dédié.

## Propositions corrigées, rejetées ou différées

- L'ancien champ texte de programme n'a pas été supprimé immédiatement : sa suppression directe aurait risqué de compromettre les données déjà créées ; un champ relationnel séparé a été ajouté.
- La configuration e-mail fictive n'a pas été remplacée par des identifiants SMTP inventés : aucun service d'envoi n'est nécessaire au périmètre actuel.
- HSTS et la redirection HTTPS dans Django n'ont pas été activés sans validation du comportement du proxy ; la redirection est prise en charge sur PythonAnywhere.
- Une transaction SQLite a été utilisée pour regrouper le parcours d'inscription, mais elle n'est pas présentée comme une preuve de sûreté face aux requêtes concurrentes.
- Le projet final a été créé dans un dossier et un dépôt séparés, afin de laisser intact le devoir précédent.

## Vérification et responsabilité

Le développement a été vérifié par étapes dans VS Code et Django Admin. Une suite de 17 tests automatisés a renvoyé `OK`. L'application a été déployée sur PythonAnywhere ; la connexion à l'administration, les données de démonstration et l'affichage de la page 404 personnalisée ont été vérifiés par l'auteur. Les tests de permissions ont été entrepris avec des comptes étudiants distincts.

L'auteur reste responsable de la compréhension du code, de son fonctionnement, de la sécurité des données et des explications données pendant la soutenance. Les limites techniques recensées dans `TESTS.md` sont explicitement reconnues. Le contenu de ce document décrit le travail réellement effectué, sans affirmer un audit externe ou des tests de charge inexistants.
