
from django.conf import settings
from django.db import models
from django.core.validators import MinValueValidator
from django.core.exceptions import ValidationError


class Programme(models.Model):
    nom = models.CharField(max_length=150, unique=True)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.nom


class Etudiant(models.Model):
    utilisateur = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='profil_etudiant'
    )

    nom = models.CharField(max_length=100)
    prenom = models.CharField(max_length=100)

    # Champ historique conservé
    programme = models.CharField(max_length=150)

    programme_reference = models.ForeignKey(
        Programme,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='etudiants'
    )

    remarque = models.TextField(blank=True, null=True)
    date_inscription = models.DateField(auto_now_add=True)

    cours = models.ManyToManyField(
        'Cours',
        through='Inscription',
        related_name='etudiants'
    )

    def __str__(self):
        return f"{self.prenom} {self.nom}"


class Cours(models.Model):
    code = models.CharField(max_length=20, unique=True)
    titre = models.CharField(max_length=200)

    programme = models.ForeignKey(
        Programme,
        on_delete=models.PROTECT,
        related_name='cours'
    )

    capacite = models.PositiveIntegerField(
        default=30,
        validators=[MinValueValidator(1)]
    )

    class Meta:
        verbose_name = "Cours"
        verbose_name_plural = "Cours"

    def places_restantes(self):
        places_occupees = self.inscriptions.count()
        return max(0, self.capacite - places_occupees)

    def __str__(self):
        return f"{self.code} - {self.titre}"


class Inscription(models.Model):
    etudiant = models.ForeignKey(
        Etudiant,
        on_delete=models.CASCADE,
        related_name='inscriptions'
    )

    cours = models.ForeignKey(
        Cours,
        on_delete=models.CASCADE,
        related_name='inscriptions'
    )

    date_inscription = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['etudiant', 'cours'],
                name='inscription_unique_etudiant_cours'
            )
        ]

    def clean(self):
        super().clean()

        if not self.etudiant_id or not self.cours_id:
            return

        doublon = Inscription.objects.filter(
            etudiant_id=self.etudiant_id,
            cours_id=self.cours_id
        ).exclude(pk=self.pk).exists()

        if doublon:
            raise ValidationError({
                'cours': "Cet étudiant est déjà inscrit à ce cours."
            })

        inscrits = Inscription.objects.filter(
            cours_id=self.cours_id
        ).exclude(pk=self.pk).count()

        if inscrits >= self.cours.capacite:
            raise ValidationError({
                'cours': "Ce cours est complet. Aucune place disponible."
            })

    def save(self, *args, **kwargs):
        self.full_clean()
        return super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.etudiant} - {self.cours}"
