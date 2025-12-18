from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from .models import Offre
from .forms import OffreForm
from candidates.models import Candidature, Candidat


def liste_offres(request):
    """Liste toutes les offres actives"""
    offres = Offre.objects.filter(active=True)
    
    # Filtres de recherche
    search = request.GET.get('search', '')
    ville = request.GET.get('ville', '')
    type_contrat = request.GET.get('type_contrat', '')
    
    if search:
        offres = offres.filter(
            Q(titre__icontains=search) | 
            Q(entreprise__icontains=search) |
            Q(description__icontains=search)
        )
    
    if ville:
        offres = offres.filter(ville__icontains=ville)
    
    if type_contrat:
        offres = offres.filter(type_contrat=type_contrat)
    
    context = {
        'offres': offres,
        'search': search,
        'ville': ville,
        'type_contrat': type_contrat,
    }
    return render(request, 'recruiters/liste_offres.html', context)


def detail_offre(request, offre_id):
    """Détail d'une offre"""
    offre = get_object_or_404(Offre, id=offre_id, active=True)
    
    # Si l'utilisateur est connecté et a un profil candidat
    candidature_existante = None
    score_match = 0
    
    if request.user.is_authenticated:
        try:
            candidat = request.user.candidat
            # Vérifier si déjà postulé
            candidature_existante = Candidature.objects.filter(
                candidat=candidat, 
                offre=offre
            ).first()
            
            # Calculer le score de match
            from candidates.views import calculer_score_match
            score_match = calculer_score_match(candidat, offre)
            
        except Candidat.DoesNotExist:
            pass
    
    context = {
        'offre': offre,
        'candidature_existante': candidature_existante,
        'score_match': score_match,
    }
    return render(request, 'recruiters/detail_offre.html', context)


@login_required
def dashboard_recruteur(request):
    """Dashboard du recruteur"""
    mes_offres = Offre.objects.filter(recruteur=request.user)
    
    # Statistiques
    total_offres = mes_offres.count()
    total_candidatures = Candidature.objects.filter(offre__in=mes_offres).count()
    
    context = {
        'mes_offres': mes_offres,
        'total_offres': total_offres,
        'total_candidatures': total_candidatures,
    }
    return render(request, 'recruiters/dashboard_recruteur.html', context)


@login_required
def candidatures_offre(request, offre_id):
    """Liste des candidatures pour une offre (vue recruteur)"""
    offre = get_object_or_404(Offre, id=offre_id, recruteur=request.user)
    candidatures = Candidature.objects.filter(offre=offre).order_by('-score_match')
    
    context = {
        'offre': offre,
        'candidatures': candidatures
    }
    return render(request, 'recruiters/candidatures_offre.html', context)


@login_required
def creer_offre(request):
    """Créer une nouvelle offre d'emploi"""
    if request.method == 'POST':
        form = OffreForm(request.POST, user=request.user)
        if form.is_valid():
            offre = form.save(commit=False)
            offre.recruteur = request.user
            offre.save()
            form.save_m2m()  # pour les ManyToMany comme competences_requises
            messages.success(request, "Offre créée avec succès !")
            return redirect('recruiters:dashboard_recruteur')
    else:
        form = OffreForm(user=request.user)
    
    return render(request, 'recruiters/creer_offre.html', {'form': form})


@login_required
def modifier_offre(request, offre_id):
    """Modifier une offre d'emploi"""
    offre = get_object_or_404(Offre, id=offre_id, recruteur=request.user)
    
    if request.method == 'POST':
        form = OffreForm(request.POST, instance=offre, user=request.user)
        if form.is_valid():
            form.save()
            form.save_m2m()
            messages.success(request, "Offre modifiée avec succès !")
            return redirect('recruiters:dashboard_recruteur')
    else:
        form = OffreForm(instance=offre, user=request.user)
    
    return render(request, 'recruiters/creer_offre.html', {'form': form, 'editing': True, 'offre': offre})
