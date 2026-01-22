from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.conf import settings
import requests
import logging
from .models import Candidat, Candidature, Competence
from recruiters.models import Offre
from .forms import CandidatForm

logger = logging.getLogger(__name__)


def extract_skills_from_cv(cv_file):
    """
    Appelle l'API AI pour extraire les compétences du CV
    Retourne une liste de compétences extraites
    """
    try:
        api_url = getattr(settings, 'CV_EXTRACTION_API_URL', 'http://localhost:8000/extract-from-cv')
        
        # Lire le contenu du fichier
        cv_file.seek(0)  # S'assurer qu'on est au début du fichier
        file_content = cv_file.read()
        cv_file.seek(0)  # Reset pour que Django puisse le lire à nouveau
        
        # Préparer le fichier pour l'upload
        files = {'file': (cv_file.name, file_content, cv_file.content_type)}
        
        # Appeler l'API
        response = requests.post(
            api_url,
            files=files,
            timeout=30  # Timeout de 30 secondes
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


def match_and_add_competences(candidat, skills_list):
    """
    Match les compétences extraites avec celles de la base de données
    et les ajoute au candidat. Crée les compétences qui n'existent pas.
    """
    if not skills_list:
        return []
    
    competences_ajoutees = []
    skill_name_lower = {}  # Cache pour éviter les recherches multiples
    
    for skill_name in skills_list:
        if not skill_name or not skill_name.strip():
            continue
            
        skill_name = skill_name.strip()
        skill_lower = skill_name.lower()
        
        # Éviter les doublons dans la même extraction
        if skill_lower in skill_name_lower:
            continue
        
        # Chercher une compétence existante (insensible à la casse)
        competence = None
        try:
            # Chercher exact (insensible à la casse)
            competence = Competence.objects.filter(nom__iexact=skill_name).first()
            
            # Si pas trouvé, chercher par similarité (contient)
            if not competence:
                # Chercher si le nom de la compétence contient le skill ou vice versa
                all_competences = Competence.objects.all()
                for comp in all_competences:
                    comp_lower = comp.nom.lower()
                    if skill_lower == comp_lower or skill_lower in comp_lower or comp_lower in skill_lower:
                        competence = comp
                        break
        except Exception as e:
            logger.error(f"Error searching for competence {skill_name}: {str(e)}")
            continue
        
        # Si la compétence n'existe pas, la créer
        if not competence:
            # Déterminer la catégorie (par défaut 'technique')
            categorie = 'technique'
            
            # Liste de mots-clés pour les soft skills
            soft_skills_keywords = ['communication', 'leadership', 'team', 'équipe', 'gestion', 'projet', 
                                   'résolution', 'créativité', 'adaptabilité', 'organisation', 'temps', 'analyse',
                                   'collaboration', 'empathie', 'négociation', 'présentation']
            
            # Liste de mots-clés pour les langues
            langues_keywords = ['français', 'anglais', 'arabe', 'espagnol', 'allemand', 'italien', 
                              'french', 'english', 'spanish', 'german', 'italian', 'arabic']
            
            if any(keyword in skill_lower for keyword in soft_skills_keywords):
                categorie = 'soft_skill'
            elif any(keyword in skill_lower for keyword in langues_keywords):
                categorie = 'langue'
            
            # Créer la nouvelle compétence
            try:
                # Normaliser le nom (première lettre en majuscule, reste en minuscule)
                nom_normalise = skill_name.title()
                competence = Competence.objects.create(
                    nom=nom_normalise,
                    categorie=categorie
                )
            except Exception as e:
                logger.error(f"Error creating competence {skill_name}: {str(e)}")
                continue
        
        # Ajouter la compétence au candidat si elle n'est pas déjà présente
        if competence and competence not in candidat.competences.all():
            candidat.competences.add(competence)
            competences_ajoutees.append(competence.nom)
            skill_name_lower[skill_lower] = competence  # Cache pour éviter les doublons
    
    return competences_ajoutees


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
            # Les compétences sont gérées uniquement via l'extraction du CV, pas via le formulaire
            
            # Si un CV a été uploadé, extraire les compétences automatiquement
            if 'cv' in request.FILES and request.FILES['cv']:
                cv_file = request.FILES['cv']
                messages.info(request, "Extraction des compétences depuis votre CV en cours...")
                
                # Extraire les compétences du CV
                skills_extracted = extract_skills_from_cv(cv_file)
                
                if skills_extracted:
                    # Matcher et ajouter les compétences
                    competences_ajoutees = match_and_add_competences(candidat, skills_extracted)
                    
                    if competences_ajoutees:
                        messages.success(
                            request, 
                            f"Profil créé avec succès ! {len(competences_ajoutees)} compétence(s) ajoutée(s) automatiquement depuis votre CV."
                        )
                    else:
                        messages.success(request, "Profil créé avec succès !")
                else:
                    messages.success(request, "Profil créé avec succès ! (Impossible d'extraire les compétences du CV)")
            else:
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
            # Vérifier si un nouveau CV a été uploadé
            cv_uploaded = 'cv' in request.FILES and request.FILES['cv']
            old_cv = candidat.cv
            
            # Sauvegarder le formulaire
            candidat = form.save(commit=False)
            candidat.save()
            # Les compétences sont gérées uniquement via l'extraction du CV, pas via le formulaire
            
            # Si un nouveau CV a été uploadé, extraire les compétences automatiquement
            if cv_uploaded:
                cv_file = request.FILES['cv']
                messages.info(request, "Extraction des compétences depuis votre nouveau CV en cours...")
                
                # Extraire les compétences du CV
                skills_extracted = extract_skills_from_cv(cv_file)
                
                if skills_extracted:
                    # Matcher et ajouter les compétences
                    competences_ajoutees = match_and_add_competences(candidat, skills_extracted)
                    
                    if competences_ajoutees:
                        messages.success(
                            request, 
                            f"Profil mis à jour avec succès ! {len(competences_ajoutees)} compétence(s) ajoutée(s) automatiquement depuis votre CV."
                        )
                    else:
                        messages.success(request, "Profil mis à jour avec succès !")
                else:
                    messages.success(request, "Profil mis à jour avec succès ! (Impossible d'extraire les compétences du CV)")
            else:
                messages.success(request, "Profil mis à jour avec succès !")
            
            return redirect('candidates:dashboard_candidat')
    else:
        form = CandidatForm(instance=candidat)

    return render(request, 'candidates/creer_profil.html', {'form': form, 'editing': True})


@login_required
def dashboard_candidat(request):
    """Dashboard du candidat avec recommandations et statistiques"""
    # Afficher le message de bienvenue Google si présent dans la session
    welcome_message = request.session.pop('welcome_message', None)
    if welcome_message:
        messages.success(request, welcome_message)
    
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
    
    # Statistiques
    candidatures = Candidature.objects.filter(candidat=candidat)
    total_candidatures = candidatures.count()
    candidatures_en_attente = candidatures.filter(statut='en_attente').count()
    candidatures_vues = candidatures.filter(statut='vue').count()
    candidatures_retenues = candidatures.filter(statut='retenue').count()
    candidatures_entretien = candidatures.filter(statut='entretien').count()
    candidatures_acceptees = candidatures.filter(statut='acceptee').count()
    candidatures_refusees = candidatures.filter(statut='refusee').count()
    
    # Score moyen de matching
    score_moyen = 0
    if total_candidatures > 0:
        scores = [c.score_match for c in candidatures]
        score_moyen = round(sum(scores) / len(scores), 1)
    
    # Nombre de compétences
    nb_competences = candidat.competences.count()
    
    context = {
        'candidat': candidat,
        'offres_recommandees': offres_avec_score,
        'total_candidatures': total_candidatures,
        'candidatures_en_attente': candidatures_en_attente,
        'candidatures_vues': candidatures_vues,
        'candidatures_retenues': candidatures_retenues,
        'candidatures_entretien': candidatures_entretien,
        'candidatures_acceptees': candidatures_acceptees,
        'candidatures_refusees': candidatures_refusees,
        'score_moyen': score_moyen,
        'nb_competences': nb_competences,
    }
    return render(request, 'candidates/dashboard_candidat.html', context)


@login_required
def mes_candidatures(request):
    """Liste des candidatures du candidat avec détails du matching"""
    try:
        candidat = request.user.candidat
        candidatures = Candidature.objects.filter(candidat=candidat).order_by('-date_candidature')
        
        # Recalculer les scores de matching pour chaque candidature (au cas où le CV a été mis à jour)
        candidatures_avec_details = []
        for candidature in candidatures:
            # Recalculer le score actuel
            score_actuel = calculer_score_match(candidat, candidature.offre)
            
            # Calculer les détails du matching
            competences_candidat = set(candidat.competences.all())
            competences_requises = set(candidature.offre.competences_requises.all())
            competences_communes = competences_candidat & competences_requises
            competences_manquantes = competences_requises - competences_candidat
            
            # Calculer les scores par critère
            score_competences = 0
            if competences_requises:
                score_competences = (len(competences_communes) / len(competences_requises)) * 50
            else:
                score_competences = 25
            
            score_experience = 0
            exp_candidat = candidat.annees_experience
            exp_min = candidature.offre.annees_experience_min
            exp_max = candidature.offre.annees_experience_max or 100
            if exp_min <= exp_candidat <= exp_max:
                score_experience = 25
            elif exp_candidat >= exp_min:
                score_experience = 15
            else:
                ratio = exp_candidat / exp_min if exp_min > 0 else 0
                score_experience = ratio * 15
            
            score_etudes = 0
            niveaux = ['bac', 'bac+2', 'bac+3', 'bac+5', 'doctorat']
            try:
                niveau_candidat_index = niveaux.index(candidat.niveau_etude)
                niveau_offre_index = niveaux.index(candidature.offre.niveau_etude_min)
                if niveau_candidat_index >= niveau_offre_index:
                    score_etudes = 15
                else:
                    score_etudes = (niveau_candidat_index / niveau_offre_index) * 10
            except ValueError:
                score_etudes = 7
            
            score_localisation = 10 if candidat.ville.lower() == candidature.offre.ville.lower() else 5
            
            # Mettre à jour le score si différent
            if candidature.score_match != score_actuel:
                candidature.score_match = score_actuel
                candidature.save()
            
            candidatures_avec_details.append({
                'candidature': candidature,
                'score_actuel': score_actuel,
                'competences_communes': competences_communes,
                'competences_manquantes': competences_manquantes,
                'competences_requises': competences_requises,
                'score_competences': round(score_competences, 1),
                'score_experience': round(score_experience, 1),
                'score_etudes': round(score_etudes, 1),
                'score_localisation': round(score_localisation, 1),
            })
        
    except Candidat.DoesNotExist:
        messages.warning(request, "Créez votre profil candidat.")
        return redirect('candidates:creer_profil')
    
    context = {
        'candidatures_avec_details': candidatures_avec_details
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
