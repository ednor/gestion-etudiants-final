
from django.contrib import admin
from .models import Programme, Etudiant, Cours, Inscription


@admin.register(Programme)
class ProgrammeAdmin(admin.ModelAdmin):
    list_display = ('nom', 'description')
    search_fields = ('nom',)


@admin.register(Etudiant)
class EtudiantAdmin(admin.ModelAdmin):
    list_display = (
        'nom',
        'prenom',
        'programme',
        'programme_reference',
        'date_inscription'
    )
    search_fields = ('nom', 'prenom', 'programme')
    list_filter = ('programme_reference', 'date_inscription')
    ordering = ('nom', 'prenom')


@admin.register(Cours)
class CoursAdmin(admin.ModelAdmin):
    list_display = (
        'code',
        'titre',
        'programme',
        'capacite',
        'places_disponibles'
    )
    search_fields = ('code', 'titre')
    list_filter = ('programme',)

    @admin.display(description='Places restantes')
    def places_disponibles(self, obj):
        return obj.places_restantes()


@admin.register(Inscription)
class InscriptionAdmin(admin.ModelAdmin):
    list_display = (
        'etudiant',
        'cours',
        'date_inscription'
    )
    search_fields = (
        'etudiant__nom',
        'etudiant__prenom',
        'cours__code',
        'cours__titre'
    )
    list_filter = ('cours__programme', 'date_inscription')
    ordering = ('-date_inscription',)
