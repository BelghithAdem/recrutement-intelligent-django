from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from django.conf import settings
import requests
import logging
from .models import Offre
from .forms import OffreForm
from candidates.models import Candidature, Candidat, Competence

logger = logging.getLogger(__name__)


def liste_offres(request):
    """Liste toutes les offres actives avec scores de matching si candidat"""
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
    
    # Calculer les scores de matching si l'utilisateur est un candidat
    offres_avec_score = []
    candidat = None
    
    if request.user.is_authenticated:
        try:
            candidat = request.user.candidat
        except Candidat.DoesNotExist:
            pass
    
    for offre in offres:
        score_match = 0
        if candidat:
            from candidates.views import calculer_score_match
            score_match = calculer_score_match(candidat, offre)
        
        offres_avec_score.append({
            'offre': offre,
            'score_match': score_match
        })
    
    # Trier par score de matching si candidat
    if candidat:
        offres_avec_score.sort(key=lambda x: x['score_match'], reverse=True)
    
    context = {
        'offres': [item['offre'] for item in offres_avec_score],
        'offres_avec_score': offres_avec_score,
        'search': search,
        'ville': ville,
        'type_contrat': type_contrat,
        'is_candidat': candidat is not None,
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
    
    # Statistiques
    total = candidatures.count()
    acceptees = candidatures.filter(statut='acceptee').count()
    refusees = candidatures.filter(statut='refusee').count()
    en_attente = candidatures.filter(statut='en_attente').count()
    
    context = {
        'offre': offre,
        'candidatures': candidatures,
        'total': total,
        'acceptees': acceptees,
        'refusees': refusees,
        'en_attente': en_attente,
    }
    return render(request, 'recruiters/candidatures_offre.html', context)


@login_required
def accepter_candidature(request, candidature_id):
    """Accepter une candidature"""
    candidature = get_object_or_404(Candidature, id=candidature_id)
    # Vérifier que le recruteur est bien le propriétaire de l'offre
    if candidature.offre.recruteur != request.user:
        messages.error(request, "Vous n'avez pas la permission d'effectuer cette action.")
        return redirect('recruiters:dashboard_recruteur')
    
    candidature.statut = 'acceptee'
    candidature.save()
    messages.success(request, f"Candidature de {candidature.candidat.user.get_full_name()} acceptée avec succès !")
    
    return redirect('recruiters:candidatures_offre', offre_id=candidature.offre.id)


@login_required
def refuser_candidature(request, candidature_id):
    """Refuser une candidature"""
    candidature = get_object_or_404(Candidature, id=candidature_id)
    # Vérifier que le recruteur est bien le propriétaire de l'offre
    if candidature.offre.recruteur != request.user:
        messages.error(request, "Vous n'avez pas la permission d'effectuer cette action.")
        return redirect('recruiters:dashboard_recruteur')
    
    candidature.statut = 'refusee'
    candidature.save()
    messages.info(request, f"Candidature de {candidature.candidat.user.get_full_name()} refusée.")
    
    return redirect('recruiters:candidatures_offre', offre_id=candidature.offre.id)


@login_required
def changer_statut_candidature(request, candidature_id):
    """Changer le statut d'une candidature (POST avec nouveau statut)"""
    if request.method == 'POST':
        candidature = get_object_or_404(Candidature, id=candidature_id)
        # Vérifier que le recruteur est bien le propriétaire de l'offre
        if candidature.offre.recruteur != request.user:
            messages.error(request, "Vous n'avez pas la permission d'effectuer cette action.")
            return redirect('recruiters:dashboard_recruteur')
        
        nouveau_statut = request.POST.get('statut')
        if nouveau_statut in ['en_attente', 'vue', 'retenue', 'entretien', 'acceptee', 'refusee']:
            ancien_statut = candidature.statut
            candidature.statut = nouveau_statut
            candidature.save()
            
            statut_display = candidature.get_statut_display()
            messages.success(request, f"Statut changé en : {statut_display}")
        else:
            messages.error(request, "Statut invalide.")
        
        return redirect('recruiters:candidatures_offre', offre_id=candidature.offre.id)
    
    return redirect('recruiters:dashboard_recruteur')


@login_required
def creer_offre(request):
    """Créer une nouvelle offre d'emploi"""
    if request.method == 'POST':
        form = OffreForm(request.POST, user=request.user)
        if form.is_valid():
            offre = form.save(commit=False)
            offre.recruteur = request.user
            offre.save()
            
            # Traiter les compétences saisies manuellement
            competences_text = form.cleaned_data.get('competences_text', '')
            if competences_text:
                competences_list = [comp.strip() for comp in competences_text.split(',') if comp.strip()]
                competences_objects = []
                
                for comp_nom in competences_list:
                    # Trouver ou créer la compétence
                    competence, created = Competence.objects.get_or_create(
                        nom=comp_nom,
                        defaults={'categorie': 'technique'}  # Par défaut technique
                    )
                    competences_objects.append(competence)
                
                # Associer les compétences à l'offre
                offre.competences_requises.set(competences_objects)
            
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
            
            # Traiter les compétences saisies manuellement
            competences_text = form.cleaned_data.get('competences_text', '')
            if competences_text:
                competences_list = [comp.strip() for comp in competences_text.split(',') if comp.strip()]
                competences_objects = []
                
                for comp_nom in competences_list:
                    # Trouver ou créer la compétence
                    competence, created = Competence.objects.get_or_create(
                        nom=comp_nom,
                        defaults={'categorie': 'technique'}  # Par défaut technique
                    )
                    competences_objects.append(competence)
                
                # Associer les compétences à l'offre
                offre.competences_requises.set(competences_objects)
            else:
                # Si aucune compétence, supprimer toutes les associations
                offre.competences_requises.clear()
            
            messages.success(request, "Offre modifiée avec succès !")
            return redirect('recruiters:dashboard_recruteur')
    else:
        form = OffreForm(instance=offre, user=request.user)
    
    return render(request, 'recruiters/creer_offre.html', {'form': form, 'editing': True, 'offre': offre})


def extract_skills_from_cv(cv_file):
    """
    Appelle l'API AI pour extraire les compétences du CV
    Retourne une liste de compétences extraites
    """
    try:
        api_url = getattr(settings, 'CV_EXTRACTION_API_URL', 'http://localhost:8000/extract-from-cv')
        
        # Lire le contenu du fichier
        cv_file.seek(0)
        file_content = cv_file.read()
        cv_file.seek(0)
        
        # Préparer le fichier pour l'upload
        files = {'file': (cv_file.name, file_content, cv_file.content_type)}
        
        # Appeler l'API
        response = requests.post(
            api_url,
            files=files,
            timeout=30
        )
        
        if response.status_code == 200:
            data = response.json()
            skills = data.get('skills', [])
            return skills
        else:
            logger.warning(f"API returned status {response.status_code}: {response.text}")
            return []
            
    except requests.exceptions.RequestException as e:
        logger.error(f"Error calling CV extraction API: {str(e)}")
        return []
    except Exception as e:
        logger.error(f"Unexpected error in extract_skills_from_cv: {str(e)}")
        return []


def calculer_score_match_cv(cv_skills_list, offre):
    """
    Calcule le score de matching entre les compétences extraites du CV et une offre
    Retourne un score entre 0 et 100 basé uniquement sur les compétences
    """
    if not cv_skills_list or not offre.competences_requises.exists():
        return 0
    
    # Convertir les compétences de l'offre en dict {nom_lower: nom_original}
    competences_requises_dict = {comp.nom.lower(): comp.nom for comp in offre.competences_requises.all()}
    competences_requises_lower = set(competences_requises_dict.keys())
    
    # Convertir les compétences du CV en set (lowercase)
    cv_skills_set = set(skill.lower().strip() for skill in cv_skills_list if skill and skill.strip())
    
    # Trouver les compétences communes (matching exact ou partiel)
    competences_communes_lower = set()
    for cv_skill in cv_skills_set:
        # Matching exact
        if cv_skill in competences_requises_lower:
            competences_communes_lower.add(cv_skill)
        else:
            # Matching partiel (si le nom contient ou est contenu)
            for req_skill_lower in competences_requises_lower:
                if cv_skill in req_skill_lower or req_skill_lower in cv_skill:
                    competences_communes_lower.add(req_skill_lower)
                    break
    
    # Calculer le score (basé sur le pourcentage de compétences requises trouvées)
    if competences_requises_lower:
        score = (len(competences_communes_lower) / len(competences_requises_lower)) * 100
        return round(min(score, 100))
    
    return 0


@login_required
def recommendation_recruteur(request):
    """Page de recommendation pour les recruteurs - Analyse de CV"""
    mes_offres = Offre.objects.filter(recruteur=request.user, active=True).order_by('-date_creation')
    
    result = None
    selected_offre = None
    
    if request.method == 'POST':
        offre_id = request.POST.get('offre_id')
        cv_file = request.FILES.get('cv')
        
        if not offre_id:
            messages.error(request, "Veuillez sélectionner une offre.")
        elif not cv_file:
            messages.error(request, "Veuillez télécharger un CV.")
        else:
            try:
                selected_offre = get_object_or_404(Offre, id=offre_id, recruteur=request.user)
                
                # Extraire les compétences du CV
                cv_skills = extract_skills_from_cv(cv_file)
                
                if not cv_skills:
                    messages.warning(request, "Aucune compétence n'a pu être extraite du CV. Veuillez vérifier le format du fichier.")
                else:
                    # Calculer le score de matching
                    score_match = calculer_score_match_cv(cv_skills, selected_offre)
                    
                    # Trouver les compétences communes et manquantes
                    competences_requises = set(comp.nom.lower() for comp in selected_offre.competences_requises.all())
                    cv_skills_set = set(skill.lower().strip() for skill in cv_skills if skill and skill.strip())
                    
                    competences_communes = []
                    competences_manquantes = []
                    
                    for req_comp in selected_offre.competences_requises.all():
                        req_comp_lower = req_comp.nom.lower()
                        found = False
                        
                        # Vérifier matching exact
                        if req_comp_lower in cv_skills_set:
                            competences_communes.append(req_comp.nom)
                            found = True
                        else:
                            # Vérifier matching partiel
                            for cv_skill in cv_skills_set:
                                if req_comp_lower in cv_skill or cv_skill in req_comp_lower:
                                    competences_communes.append(req_comp.nom)
                                    found = True
                                    break
                        
                        if not found:
                            competences_manquantes.append(req_comp.nom)
                    
                    result = {
                        'score_match': score_match,
                        'cv_skills': cv_skills,
                        'competences_communes': competences_communes,
                        'competences_manquantes': competences_manquantes,
                        'competences_requises': [comp.nom for comp in selected_offre.competences_requises.all()],
                        'offre': selected_offre,
                        'cv_filename': cv_file.name
                    }
                    
            except Exception as e:
                logger.error(f"Error in recommendation_recruteur: {str(e)}")
                messages.error(request, f"Une erreur est survenue lors de l'analyse du CV: {str(e)}")
    
    context = {
        'mes_offres': mes_offres,
        'result': result,
        'selected_offre': selected_offre,
    }
    return render(request, 'recruiters/recommendation.html', context)
