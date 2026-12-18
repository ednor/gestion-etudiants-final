
from django import forms
from .models import Etudiant, Cours


class EtudiantForm(forms.ModelForm):
    class Meta:
        model = Etudiant
        fields = [
            'nom',
            'prenom',
            'programme',
            'remarque',
        ]
        widgets = {
            'nom': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': "Nom de l'étudiant",
            }),
            'prenom': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': "Prénom de l'étudiant",
            }),
            'programme': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ex. Informatique',
            }),
            'remarque': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Remarque facultative',
            }),
        }


class CoursForm(forms.ModelForm):
    class Meta:
        model = Cours
        fields = ['code', 'titre', 'programme', 'capacite']

        widgets = {
            'code': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ex. CIN202',
            }),
            'titre': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Intitulé du cours',
            }),
            'programme': forms.Select(attrs={
                'class': 'form-select',
            }),
            'capacite': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 1,
            }),
        }

    def clean_capacite(self):
        capacite = self.cleaned_data['capacite']

        if self.instance.pk:
            inscrits = self.instance.inscriptions.count()

            if capacite < inscrits:
                raise forms.ValidationError(
                    f"Ce cours compte déjà {inscrits} inscrit(s). "
                    "La capacité ne peut pas être inférieure."
                )

        return capacite
