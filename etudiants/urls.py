
from django.urls import path
from . import views

urlpatterns = [
    # Authentification
    path('connexion/', views.connexion, name='connexion'),
    path('deconnexion/', views.deconnexion, name='deconnexion'),
    path('mon-profil/', views.mon_profil, name='mon_profil'),

    # Étudiants
    path('', views.liste_etudiants, name='liste_etudiants'),
    path(
        'etudiant/creer/',
        views.etudiant_create,
        name='etudiant_create'
    ),
    path(
        'etudiant/<int:pk>/',
        views.detail_etudiant,
        name='detail_etudiant'
    ),
    path(
        'etudiant/<int:pk>/modifier/',
        views.etudiant_update,
        name='etudiant_update'
    ),
    path(
        'etudiant/<int:pk>/supprimer/',
        views.etudiant_delete,
        name='etudiant_delete'
    ),

    # Cours
    path('cours/', views.liste_cours, name='liste_cours'),
    path('cours/creer/', views.cours_create, name='cours_create'),
    path(
        'cours/<int:pk>/',
        views.cours_detail,
        name='cours_detail'
    ),
    path(
        'cours/<int:pk>/modifier/',
        views.cours_update,
        name='cours_update'
    ),
    path(
        'cours/<int:pk>/supprimer/',
        views.cours_delete,
        name='cours_delete'
    ),

    # Inscriptions
    path(
        'mes-inscriptions/',
        views.mes_inscriptions,
        name='mes_inscriptions'
    ),
    path(
        'cours/<int:pk>/inscrire/',
        views.inscrire_cours,
        name='inscrire_cours'
    ),
    path(
        'inscription/<int:pk>/annuler/',
        views.annuler_inscription,
        name='annuler_inscription'
    ),
]
