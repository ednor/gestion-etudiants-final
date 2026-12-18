
from functools import wraps

from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.core.exceptions import PermissionDenied, ValidationError
from django.core.paginator import Paginator
from django.db import IntegrityError, transaction
from django.db.models import Q
from django.db.models.deletion import ProtectedError
from django.shortcuts import render, redirect, get_object_or_404
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from .forms import EtudiantForm, CoursForm
from .models import Etudiant, Cours, Inscription


# =========================================
# AUTHENTIFICATION ET PERMISSIONS
# =========================================

def gestionnaire_requis(view_func):
    @wraps(view_func)
    @login_required(login_url='connexion')
    def wrapper(request, *args, **kwargs):
        if not request.user.is_staff:
            raise PermissionDenied(
                "Accès réservé aux gestionnaires."
            )
        return view_func(request, *args, **kwargs)
    return wrapper


def profil_connecte(request):
    return get_object_or_404(
        Etudiant,
        utilisateur=request.user
    )


def connexion(request):
    if request.user.is_authenticated:
        if request.user.is_staff:
            return redirect('liste_etudiants')
        return redirect('mon_profil')

    form = AuthenticationForm(
        request,
        data=request.POST or None
    )

    if request.method == 'POST' and form.is_valid():
        login(request, form.get_user())

        destination = request.POST.get('next', '')

        if not url_has_allowed_host_and_scheme(
            destination,
            allowed_hosts={request.get_host()},
            require_https=request.is_secure()
        ):
            destination = ''

        if destination:
            return redirect(destination)

        if request.user.is_staff:
            return redirect('liste_etudiants')

        return redirect('mon_profil')

    return render(
        request,
        'etudiants/connexion.html',
        {
            'form': form,
            'next': (
                request.POST.get('next', '')
                if request.method == 'POST'
                else request.GET.get('next', '')
            )
        }
    )


@require_POST
@login_required(login_url='connexion')
def deconnexion(request):
    logout(request)
    messages.success(request, "Déconnexion réussie.")
    return redirect('connexion')


@login_required(login_url='connexion')
def mon_profil(request):
    if request.user.is_staff:
        return redirect('liste_etudiants')

    etudiant = profil_connecte(request)

    return render(
        request,
        'etudiants/etudiant_detail.html',
        {
            'etudiant': etudiant,
            'lecture_seule': True
        }
    )


# =========================================
# CRUD ETUDIANTS
# =========================================

@gestionnaire_requis
def liste_etudiants(request):
    etudiants = Etudiant.objects.all().order_by(
        'nom', 'prenom'
    )
    return render(
        request,
        'etudiants/etudiant_list.html',
        {'etudiants': etudiants}
    )


@gestionnaire_requis
def etudiant_create(request):
    form = EtudiantForm(request.POST or None)

    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, "Étudiant créé avec succès.")
        return redirect('liste_etudiants')

    return render(
        request,
        'etudiants/etudiant_form.html',
        {'form': form, 'mode': 'creation'}
    )


@login_required(login_url='connexion')
def detail_etudiant(request, pk):
    etudiant = get_object_or_404(Etudiant, pk=pk)

    if (
        not request.user.is_staff
        and etudiant.utilisateur_id != request.user.pk
    ):
        raise PermissionDenied(
            "Vous ne pouvez consulter que votre fiche."
        )

    return render(
        request,
        'etudiants/etudiant_detail.html',
        {
            'etudiant': etudiant,
            'lecture_seule': not request.user.is_staff
        }
    )


@gestionnaire_requis
def etudiant_update(request, pk):
    etudiant = get_object_or_404(Etudiant, pk=pk)
    form = EtudiantForm(
        request.POST or None,
        instance=etudiant
    )

    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, "Étudiant modifié avec succès.")
        return redirect('detail_etudiant', pk=etudiant.pk)

    return render(
        request,
        'etudiants/etudiant_form.html',
        {
            'form': form,
            'mode': 'modification',
            'etudiant': etudiant
        }
    )


@gestionnaire_requis
def etudiant_delete(request, pk):
    etudiant = get_object_or_404(Etudiant, pk=pk)

    if request.method == 'POST':
        etudiant.delete()
        messages.success(request, "Étudiant supprimé avec succès.")
        return redirect('liste_etudiants')

    return render(
        request,
        'etudiants/etudiant_confirm_delete.html',
        {'etudiant': etudiant}
    )


# =========================================
# CRUD COURS
# =========================================

@login_required(login_url='connexion')
def liste_cours(request):
    recherche = request.GET.get('q', '').strip()

    cours = Cours.objects.select_related(
        'programme'
    ).order_by('code')

    if recherche:
        cours = cours.filter(
            Q(code__icontains=recherche)
            | Q(titre__icontains=recherche)
            | Q(programme__nom__icontains=recherche)
        )

    paginator = Paginator(cours, 5)
    page = paginator.get_page(request.GET.get('page'))

    return render(
        request,
        'etudiants/cours_list.html',
        {'page': page, 'recherche': recherche}
    )


@gestionnaire_requis
def cours_create(request):
    form = CoursForm(request.POST or None)

    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, "Cours créé avec succès.")
        return redirect('liste_cours')

    return render(
        request,
        'etudiants/cours_form.html',
        {'form': form, 'titre_page': 'Ajouter un cours'}
    )


@login_required(login_url='connexion')
def cours_detail(request, pk):
    cours = get_object_or_404(
        Cours.objects.select_related('programme'),
        pk=pk
    )

    deja_inscrit = False

    if not request.user.is_staff:
        etudiant = profil_connecte(request)

        deja_inscrit = Inscription.objects.filter(
            cours=cours,
            etudiant=etudiant
        ).exists()

    return render(
        request,
        'etudiants/cours_detail.html',
        {
            'cours': cours,
            'deja_inscrit': deja_inscrit
        }
    )


@gestionnaire_requis
def cours_update(request, pk):
    cours = get_object_or_404(Cours, pk=pk)
    form = CoursForm(
        request.POST or None,
        instance=cours
    )

    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, "Cours modifié avec succès.")
        return redirect('cours_detail', pk=cours.pk)

    return render(
        request,
        'etudiants/cours_form.html',
        {
            'form': form,
            'titre_page': 'Modifier un cours',
            'cours': cours
        }
    )


@gestionnaire_requis
def cours_delete(request, pk):
    cours = get_object_or_404(Cours, pk=pk)

    if request.method == 'POST':
        if cours.inscriptions.exists():
            messages.error(
                request,
                "Impossible de supprimer un cours "
                "comportant des inscriptions."
            )
            return redirect('cours_detail', pk=cours.pk)

        try:
            cours.delete()
        except ProtectedError:
            messages.error(
                request,
                "Ce cours comporte des données protégées."
            )
            return redirect('cours_detail', pk=cours.pk)

        messages.success(request, "Cours supprimé avec succès.")
        return redirect('liste_cours')

    return render(
        request,
        'etudiants/cours_confirm_delete.html',
        {'cours': cours}
    )


# =========================================
# INSCRIPTIONS AUX COURS
# =========================================

@login_required(login_url='connexion')
def mes_inscriptions(request):
    if request.user.is_staff:
        return redirect('liste_cours')

    etudiant = profil_connecte(request)

    inscriptions = Inscription.objects.filter(
        etudiant=etudiant
    ).select_related(
        'cours',
        'cours__programme'
    ).order_by('-date_inscription')

    return render(
        request,
        'etudiants/mes_inscriptions.html',
        {'inscriptions': inscriptions}
    )


@require_POST
@login_required(login_url='connexion')
def inscrire_cours(request, pk):
    if request.user.is_staff:
        raise PermissionDenied(
            "Cette inscription est réservée aux étudiants."
        )

    etudiant = profil_connecte(request)

    try:
        with transaction.atomic():
            cours = get_object_or_404(Cours, pk=pk)

            inscription = Inscription(
                etudiant=etudiant,
                cours=cours
            )
            inscription.save()

    except ValidationError as erreur:
        messages.error(
            request,
            "Inscription refusée : "
            + " ".join(erreur.messages)
        )
        return redirect('cours_detail', pk=pk)

    except IntegrityError:
        messages.error(
            request,
            "Inscription impossible ou déjà existante."
        )
        return redirect('cours_detail', pk=pk)

    messages.success(
        request,
        f"Inscription au cours {cours.code} effectuée."
    )
    return redirect('mes_inscriptions')


@require_POST
@login_required(login_url='connexion')
def annuler_inscription(request, pk):
    if request.user.is_staff:
        raise PermissionDenied(
            "Action réservée aux étudiants."
        )

    etudiant = profil_connecte(request)

    inscription = get_object_or_404(
        Inscription,
        pk=pk,
        etudiant=etudiant
    )

    inscription.delete()

    messages.success(
        request,
        "Inscription annulée avec succès."
    )
    return redirect('mes_inscriptions')
