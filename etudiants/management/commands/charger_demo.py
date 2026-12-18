
from django.core.management.base import BaseCommand

from etudiants.models import Programme, Cours, Etudiant


class Command(BaseCommand):
    help = "Charge les données de démonstration."

    def handle(self, *args, **options):
        programmes = [
            "Agronomie",
            "Médecine",
            "Informatique",
            "Gestion des affaires",
        ]

        for nom in programmes:
            Programme.objects.get_or_create(nom=nom)

        cours_demo = [
            ("AGR101", "Introduction à l'agronomie", "Agronomie", 5),
            ("CIN202", "Programmation Web II", "Informatique", 3),
            ("ECO110", "Micro Économie", "Gestion des affaires", 5),
            ("ELE112", "Électronique 1", "Informatique", 3),
            ("FGB002", "Français de base", "Gestion des affaires", 3),
            ("GES101", "Introduction à la gestion", "Gestion des affaires", 5),
            ("MAT001", "Mathématiques pour gestionnaires", "Gestion des affaires", 5),
            ("MED101", "Anatomie générale", "Médecine", 5),
            ("MED124", "Pneumologie 1", "Médecine", 3),
            ("MED308", "Pédiatrie de base", "Médecine", 5),
            ("RDM101", "Résistance des matériaux 1", "Informatique", 3),
        ]

        for code, titre, programme_nom, capacite in cours_demo:
            programme = Programme.objects.get(nom=programme_nom)

            Cours.objects.get_or_create(
                code=code,
                defaults={
                    "titre": titre,
                    "programme": programme,
                    "capacite": capacite,
                },
            )

        etudiants_demo = [
            ("Bernard", "Mickenley", "Agronomie"),
            ("Jean", "Valjean", "Informatique"),
            ("Joseph", "McIntosh", "Médecine"),
        ]

        for nom, prenom, programme_nom in etudiants_demo:
            programme = Programme.objects.get(nom=programme_nom)

            Etudiant.objects.get_or_create(
                nom=nom,
                prenom=prenom,
                defaults={
                    "programme": programme_nom,
                    "programme_reference": programme,
                },
            )

        self.stdout.write(
            self.style.SUCCESS(
                "Données de démonstration chargées avec succès."
            )
        )
