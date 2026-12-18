# Stratégie de tests, projet final CIN202

**Projet :** Gestion universitaire Django  
**Responsable :** Ednor Désir  
**Dernier résultat local communiqué :** 17 tests réussis en 1,986 s (Django `TestCase`).

## Objectifs

Vérifier la cohérence des inscriptions, l'accès aux ressources selon le rôle, la sécurité des formulaires et un parcours utilisateur allant de l'envoi du formulaire à la persistance des données.

## Méthode

Django `TestCase` crée et isole une base temporaire. Les tests utilisent des programmes, cours et comptes fictifs générés automatiquement. Le `Client` de Django simule les requêtes HTTP, et le client `enforce_csrf_checks=True` vérifie la protection CSRF. Aucun test n'exige les données de démonstration de production.

## Couverture

| Catégorie | Scénarios couverts |
| --- | --- |
| Modèles et règles métier | Capacité initiale, inscription valide, refus du doublon, refus du cours complet, libération d'une place après annulation, rejet d'une capacité nulle. |
| Authentification | Connexion d'un étudiant, redirection d'un visiteur non connecté, consultation de son profil. |
| Autorisations | Refus de modification d'une fiche, refus de consultation de la fiche d'un autre étudiant, refus de création de cours, impossibilité d'annuler une inscription appartenant à un tiers. |
| Intégration | Inscription depuis la vue jusqu'à la base, consultation et annulation ; création, modification et suppression d'un cours par un gestionnaire. |
| Interface HTTP | Recherche d'un cours par code ; refus d'un POST sans jeton CSRF. |

Le dépôt comporte 17 méthodes de test. Les tests ont été exécutés localement avec succès. L'accès à l'URL de modification des cours a également été vérifié manuellement en production depuis un compte étudiant, avec réponse 403.

## Exécution

```bash
python manage.py check
python manage.py test etudiants -v 2
```

Résultat local constaté : `Ran 17 tests ... OK`. Une exécution sur un nouveau clone et sur l'environnement PythonAnywhere reste une vérification distincte.

## Cas limites et limites connues

- La capacité `1` est couverte : la première inscription réussit et la suivante est rejetée ; l'annulation libère la place.
- Le doublon étudiant/cours est rejeté et renforcé par une contrainte d'unicité.
- La concurrence entre deux demandes d'inscription simultanées n'est **pas** testée ; une transaction seule ne garantit pas l'absence de dépassement de capacité avec SQLite.
- Les opérations de masse (`bulk_create`, `update`) peuvent contourner `save()` et `clean()` ; elles ne sont pas utilisées dans le parcours courant.
- La suite ne couvre pas encore toutes les variantes du CRUD étudiant, la pagination à plusieurs pages, le changement de capacité sous charge, la restauration de sauvegarde, la disponibilité du serveur ni un audit automatisé des en-têtes HTTP.
- Les pages d'erreur ont été préparées ; la 404 a été vérifiée visuellement en production. La page 500 n'a pas été provoquée volontairement en production.

## Critère d'acceptation

Les tests automatisés doivent terminer avec `OK`, les accès interdits doivent renvoyer 403 ou 404 selon le cas, et les parcours autorisés doivent créer ou annuler les inscriptions en base sans erreur serveur.
