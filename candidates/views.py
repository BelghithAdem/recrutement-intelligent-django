from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Candidat, Candidature, Competence
from recruiters.models import Offre
from .forms import CandidatForm


@login_required
def creer_profil(request):
    """Créer ou modifier un profil candidat"""
    try:
        candidat = request.user.candidat
        # Si le profil existe, rediriger vers la modification
        messages.info(request, "Vous avez déjà un profil candidat.")
        return redirect('candidates:dashboard_candidat')
    except Candidat.DoesNotExist:
        pass

    if request.method == 'POST':
        form = CandidatForm(request.POST, request.FILES)
        if form.is_valid():
            candidat = form.save(commit=False)
            candidat.user = request.user
            candidat.save()
            form.save_m2m()  # pour les ManyToMany comme competences
            messages.success(request, "Profil créé avec succès !")
            return redirect('candidates:dashboard_candidat')
    else:
        form = CandidatForm()

    return render(request, 'candidates/creer_profil.html', {'form': form})


@login_required
def modifier_profil(request):
    """Modifier le profil candidat"""
    try:
        candidat = request.user.candidat
    except Candidat.DoesNotExist:
        messages.warning(request, "Créez d'abord votre profil candidat.")
        return redirect('candidates:creer_profil')

    if request.method == 'POST':
        form = CandidatForm(request.POST, request.FILES, instance=candidat)
        if form.is_valid():
            form.save()
            form.save_m2m()
            messages.success(request, "Profil mis à jour avec succès !")
            return redirect('candidates:dashboard_candidat')
    else:
        form = CandidatForm(instance=candidat)

    return render(request, 'candidates/creer_profil.html', {'form': form, 'editing': True})


@login_required
def dashboard_candidat(request):
    """Dashboard du candidat avec recommandations"""
    try:
        candidat = request.user.candidat
    except Candidat.DoesNotExist:
        messages.warning(request, "Créez votre profil pour voir les recommandations.")
        return redirect('candidates:creer_profil')
    
    # Offres recommandées (calculer score pour chaque offre)
    offres_actives = Offre.objects.filter(active=True)
    offres_avec_score = []
    
    for offre in offres_actives:
        score = calculer_score_match(candidat, offre)
        offres_avec_score.append({
            'offre': offre,
            'score': score
        })
    
    # Trier par score décroissant
    offres_avec_score.sort(key=lambda x: x['score'], reverse=True)
    
    # Prendre les 10 meilleures
    top_offres = offres_avec_score[:10]
    
    context = {
        'candidat': candidat,
        'offres_recommandees': top_offres
    }
    return render(request, 'candidates/dashboard_candidat.html', context)


@login_required
def mes_candidatures(request):
    """Liste des candidatures du candidat"""
    try:
        candidat = request.user.candidat
        candidatures = Candidature.objects.filter(candidat=candidat).order_by('-date_candidature')
    except Candidat.DoesNotExist:
        messages.warning(request, "Créez votre profil candidat.")
        return redirect('candidates:creer_profil')
    
    context = {
        'candidatures': candidatures
    }
    return render(request, 'candidates/mes_candidatures.html', context)


@login_required
def postuler(request, offre_id):
    """Postuler à une offre"""
    offre = get_object_or_404(Offre, id=offre_id, active=True)
    
    try:
        candidat = request.user.candidat
    except Candidat.DoesNotExist:
        messages.error(request, "Vous devez créer un profil candidat avant de postuler.")
        return redirect('candidates:creer_profil')
    
    # Vérifier si déjà postulé
    if Candidature.objects.filter(candidat=candidat, offre=offre).exists():
        messages.warning(request, "Vous avez déjà postulé à cette offre.")
        return redirect('recruiters:detail_offre', offre_id=offre_id)
    
    if request.method == 'POST':
        lettre_motivation = request.POST.get('lettre_motivation', '')
        
        # Calculer le score de match
        score = calculer_score_match(candidat, offre)
        
        # Créer la candidature
        candidature = Candidature.objects.create(
            candidat=candidat,
            offre=offre,
            lettre_motivation=lettre_motivation,
            score_match=score
        )
        
        messages.success(request, f"Candidature envoyée avec succès ! Score de compatibilité : {score}%")
        return redirect('candidates:mes_candidatures')
    
    return render(request, 'candidates/postuler.html', {'offre': offre})


# ==================== FONCTION DE MATCHING ====================

def calculer_score_match(candidat, offre):
    """
    Calcule le score de compatibilité entre un candidat et une offre
    Retourne un score entre 0 et 100
    """
    score = 0
    
    # 1. Compétences (50 points max)
    competences_candidat = set(candidat.competences.all())
    competences_requises = set(offre.competences_requises.all())
    
    if competences_requises:
        competences_communes = competences_candidat & competences_requises
        score_competences = (len(competences_communes) / len(competences_requises)) * 50
        score += score_competences
    else:
        score += 25  # Si pas de compétences requises, score neutre
    
    # 2. Expérience (25 points max)
    exp_candidat = candidat.annees_experience
    exp_min = offre.annees_experience_min
    exp_max = offre.annees_experience_max or 100
    
    if exp_min <= exp_candidat <= exp_max:
        score += 25  # Expérience parfaite
    elif exp_candidat >= exp_min:
        score += 15  # Surqualifié
    else:
        # Pénalité si sous-qualifié
        ratio = exp_candidat / exp_min if exp_min > 0 else 0
        score += ratio * 15
    
    # 3. Niveau d'études (15 points max)
    niveaux = ['bac', 'bac+2', 'bac+3', 'bac+5', 'doctorat']
    try:
        niveau_candidat_index = niveaux.index(candidat.niveau_etude)
        niveau_offre_index = niveaux.index(offre.niveau_etude_min)
        
        if niveau_candidat_index >= niveau_offre_index:
            score += 15
        else:
            score += (niveau_candidat_index / niveau_offre_index) * 10
    except ValueError:
        score += 7  # Score neutre si erreur
    
    # 4. Localisation (10 points max)
    if candidat.ville.lower() == offre.ville.lower():
        score += 10
    else:
        score += 5  # Bonus partiel si différent (mobilité possible)
    
    return round(min(score, 100))  # Max 100 points
