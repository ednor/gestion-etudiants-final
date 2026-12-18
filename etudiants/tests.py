
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import Client, TestCase
from django.urls import reverse

from .models import Programme, Etudiant, Cours, Inscription


class GestionUniversitaireTests(TestCase):

    @classmethod
    def setUpTestData(cls):
        User = get_user_model()

        cls.gestionnaire = User.objects.create_user(
            username="gestionnaire_test",
            password="TestPassword123!",
            is_staff=True
        )

        cls.user_a = User.objects.create_user(
            username="etudiant_a",
            password="TestPassword123!"
        )

        cls.user_b = User.objects.create_user(
            username="etudiant_b",
            password="TestPassword123!"
        )

        cls.programme = Programme.objects.create(
            nom="Informatique"
        )

        cls.etudiant_a = Etudiant.objects.create(
            utilisateur=cls.user_a,
            nom="Pierre",
            prenom="Jean",
            programme="Informatique",
            programme_reference=cls.programme
        )

        cls.etudiant_b = Etudiant.objects.create(
            utilisateur=cls.user_b,
            nom="Joseph",
            prenom="Marie",
            programme="Informatique",
            programme_reference=cls.programme
        )

        cls.cours = Cours.objects.create(
            code="TEST101",
            titre="Introduction aux tests",
            programme=cls.programme,
            capacite=1
        )

    # =====================================
    # TESTS UNITAIRES
    # =====================================

    def test_nombre_places_initial(self):
        self.assertEqual(
            self.cours.places_restantes(),
            1
        )

    def test_inscription_valide(self):
        Inscription.objects.create(
            etudiant=self.etudiant_a,
            cours=self.cours
        )

        self.assertEqual(
            self.cours.places_restantes(),
            0
        )

    def test_refus_inscription_en_double(self):
        Inscription.objects.create(
            etudiant=self.etudiant_a,
            cours=self.cours
        )

        with self.assertRaises(ValidationError):
            Inscription.objects.create(
                etudiant=self.etudiant_a,
                cours=self.cours
            )

        self.assertEqual(
            Inscription.objects.filter(
                cours=self.cours
            ).count(),
            1
        )

    def test_refus_cours_complet(self):
        Inscription.objects.create(
            etudiant=self.etudiant_a,
            cours=self.cours
        )

        with self.assertRaises(ValidationError):
            Inscription.objects.create(
                etudiant=self.etudiant_b,
                cours=self.cours
            )

        self.assertEqual(
            Inscription.objects.filter(
                cours=self.cours
            ).count(),
            1
        )

    def test_annulation_libere_place(self):
        inscription = Inscription.objects.create(
            etudiant=self.etudiant_a,
            cours=self.cours
        )

        inscription.delete()

        self.assertEqual(
            self.cours.places_restantes(),
            1
        )

    def test_capacite_minimale(self):
        cours = Cours(
            code="TEST000",
            titre="Cours invalide",
            programme=self.programme,
            capacite=0
        )

        with self.assertRaises(ValidationError):
            cours.full_clean()

    # =====================================
    # TESTS D'AUTHENTIFICATION
    # =====================================

    def test_connexion_etudiant(self):
        response = self.client.post(
            reverse("connexion"),
            {
                "username": "etudiant_a",
                "password": "TestPassword123!"
            }
        )

        self.assertRedirects(
            response,
            reverse("mon_profil")
        )

    def test_page_protegee_sans_connexion(self):
        response = self.client.get(
            reverse("mes_inscriptions")
        )

        self.assertEqual(response.status_code, 302)

    def test_etudiant_consulte_son_profil(self):
        self.client.force_login(self.user_a)

        response = self.client.get(
            reverse("mon_profil")
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Pierre")

    # =====================================
    # TESTS DE CONTROLE D'ACCES
    # =====================================

    def test_interdiction_modifier_autre_etudiant(self):
        self.client.force_login(self.user_a)

        response = self.client.get(
            reverse(
                "etudiant_update",
                args=[self.etudiant_b.pk]
            )
        )

        self.assertEqual(response.status_code, 403)

    def test_interdiction_consulter_autre_fiche(self):
        self.client.force_login(self.user_a)

        response = self.client.get(
            reverse(
                "detail_etudiant",
                args=[self.etudiant_b.pk]
            )
        )

        self.assertEqual(response.status_code, 403)

    def test_interdiction_creer_cours(self):
        self.client.force_login(self.user_a)

        response = self.client.post(
            reverse("cours_create"),
            {
                "code": "NEW101",
                "titre": "Cours interdit",
                "programme": self.programme.pk,
                "capacite": 10
            }
        )

        self.assertEqual(response.status_code, 403)
        self.assertFalse(
            Cours.objects.filter(code="NEW101").exists()
        )

    def test_interdiction_annuler_inscription_autrui(self):
        inscription = Inscription.objects.create(
            etudiant=self.etudiant_b,
            cours=self.cours
        )

        self.client.force_login(self.user_a)

        response = self.client.post(
            reverse(
                "annuler_inscription",
                args=[inscription.pk]
            )
        )

        self.assertEqual(response.status_code, 404)
        self.assertTrue(
            Inscription.objects.filter(
                pk=inscription.pk
            ).exists()
        )

    # =====================================
    # TESTS D'INTEGRATION
    # =====================================

    def test_parcours_inscription_complet(self):
        self.client.force_login(self.user_a)

        response = self.client.post(
            reverse(
                "inscrire_cours",
                args=[self.cours.pk]
            )
        )

        self.assertRedirects(
            response,
            reverse("mes_inscriptions")
        )

        inscription = Inscription.objects.get(
            etudiant=self.etudiant_a,
            cours=self.cours
        )

        response = self.client.get(
            reverse("mes_inscriptions")
        )

        self.assertContains(
            response,
            "Introduction aux tests"
        )

        response = self.client.post(
            reverse(
                "annuler_inscription",
                args=[inscription.pk]
            )
        )

        self.assertRedirects(
            response,
            reverse("mes_inscriptions")
        )

        self.assertFalse(
            Inscription.objects.filter(
                pk=inscription.pk
            ).exists()
        )

    def test_crud_cours_par_gestionnaire(self):
        self.client.force_login(self.gestionnaire)

        response = self.client.post(
            reverse("cours_create"),
            {
                "code": "CRUD101",
                "titre": "Cours de démonstration",
                "programme": self.programme.pk,
                "capacite": 5
            }
        )

        self.assertRedirects(
            response,
            reverse("liste_cours")
        )

        cours = Cours.objects.get(code="CRUD101")

        response = self.client.post(
            reverse("cours_update", args=[cours.pk]),
            {
                "code": "CRUD101",
                "titre": "Cours modifié",
                "programme": self.programme.pk,
                "capacite": 6
            }
        )

        self.assertRedirects(
            response,
            reverse("cours_detail", args=[cours.pk])
        )

        cours.refresh_from_db()
        self.assertEqual(cours.titre, "Cours modifié")

        response = self.client.post(
            reverse("cours_delete", args=[cours.pk])
        )

        self.assertRedirects(
            response,
            reverse("liste_cours")
        )

        self.assertFalse(
            Cours.objects.filter(pk=cours.pk).exists()
        )

    def test_recherche_cours(self):
        self.client.force_login(self.user_a)

        response = self.client.get(
            reverse("liste_cours"),
            {"q": "TEST101"}
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Introduction aux tests")

    def test_protection_csrf(self):
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.user_a)

        response = client.post(
            reverse(
                "inscrire_cours",
                args=[self.cours.pk]
            )
        )

        self.assertEqual(response.status_code, 403)

        self.assertFalse(
            Inscription.objects.filter(
                etudiant=self.etudiant_a,
                cours=self.cours
            ).exists()
        )
