"""
Vues d'authentification utilisant Django's built-in auth
Personnalisées pour utiliser email au lieu de username
"""
from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.conf import settings
from django.contrib.auth.models import User
from django.http import HttpResponseRedirect
from datetime import timedelta
import requests
import secrets
import urllib.parse
from candidates.models import Candidat

from .forms import (
    UserRegistrationForm,
    UserLoginForm,
    PasswordResetRequestForm,
    PasswordResetOTPForm,
    PasswordResetConfirmForm,
    UserProfileForm,
    UserPasswordChangeForm
)
from .models import PasswordResetOTP, EmailVerificationOTP


def redirect_user_by_role(user):
    """Redirige l'utilisateur selon son rôle"""
    # Vérifier si c'est un candidat
    if hasattr(user, 'candidat'):
        return redirect('candidates:dashboard_candidat')
    # Sinon, c'est un recruteur (ou admin)
    elif user.is_superuser:
        return redirect('/admin/')
    else:
        return redirect('recruiters:dashboard_recruteur')


def send_verification_otp_email(user, otp_code):
    """Envoie un email avec le code OTP de vérification (HTML)"""
    subject = 'Vérification de votre compte - Recrutement Intelligent'
    
    # Rendre le template HTML
    html_message = render_to_string('emails/verification_otp.html', {
        'user': user,
        'otp_code': otp_code,
    })
    
    # Version texte simple pour les clients email qui ne supportent pas HTML
    plain_message = f"""
    Bonjour {user.get_full_name()},
    
    Merci de vous être inscrit sur notre plateforme de recrutement intelligent.
    
    Pour activer votre compte, utilisez le code suivant :
    
    {otp_code}
    
    Ce code expire dans 15 minutes.
    
    Si vous n'avez pas créé de compte, vous pouvez ignorer cet email.
    """
    
    send_mail(
        subject,
        plain_message,
        getattr(settings, 'DEFAULT_FROM_EMAIL', 'admin@gmail.com'),
        [user.email],
        html_message=html_message,
        fail_silently=False,
    )


def register(request):
    """Inscription - nécessite vérification OTP par email"""
    if request.user.is_authenticated:
        return redirect_user_by_role(request.user)
    
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            # Générer l'OTP de vérification
            otp_record = EmailVerificationOTP(user=user)
            otp_code = otp_record.generate_otp()  # Génère le code ET définit expires_at
            otp_record.save()
            
            # Envoyer l'email avec OTP
            try:
                send_verification_otp_email(user, otp_code)
                messages.success(
                    request,
                    f"Compte créé avec succès ! Un code OTP a été envoyé à {user.email}. "
                    "Vérifiez votre email pour activer votre compte."
                )
                # Stocker l'email en session pour la page de vérification
                request.session['verification_email'] = user.email
                return redirect('accounts:verify_email_otp')
            except Exception as e:
                messages.error(
                    request,
                    "Compte créé mais erreur lors de l'envoi de l'email. "
                    "Contactez le support."
                )
                return redirect('accounts:verify_email_otp')
    else:
        form = UserRegistrationForm()
    
    return render(request, 'auth/register.html', {'form': form})


def verify_email_otp(request):
    """Vérification de l'email avec OTP après inscription"""
    verification_email = request.session.get('verification_email')
    if not verification_email:
        messages.warning(request, "Veuillez d'abord vous inscrire.")
        return redirect('accounts:register')
    
    if request.method == 'POST':
        otp_code = request.POST.get('otp_code', '')
        
        try:
            user = User.objects.get(email=verification_email)
            otp_record = EmailVerificationOTP.objects.filter(
                user=user,
                otp_code=otp_code,
                is_used=False
            ).order_by('-created_at').first()
            
            if otp_record and otp_record.is_valid():
                # OTP valide, activer le compte
                user.is_active = True
                user.save()
                otp_record.is_used = True
                otp_record.save()
                
                # Nettoyer la session
                del request.session['verification_email']
                
                messages.success(
                    request,
                    "Email vérifié avec succès ! Vous pouvez maintenant vous connecter."
                )
                return redirect('accounts:user_login')
            else:
                messages.error(request, "Code OTP invalide ou expiré.")
        except User.DoesNotExist:
            messages.error(request, "Erreur. Veuillez recommencer l'inscription.")
            return redirect('accounts:register')
    
    return render(request, 'auth/verify_email_otp.html', {
        'email': verification_email
    })


def user_login(request):
    """Connexion - utilise Django's authenticate() et login()"""
    if request.user.is_authenticated:
        return redirect_user_by_role(request.user)
    
    if request.method == 'POST':
        form = UserLoginForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email']
            password = form.cleaned_data['password']
            
            # Django utilise username, mais on stocke email comme username
            try:
                user = User.objects.get(email=email)
                # Utiliser Django's authenticate()
                user = authenticate(request, username=user.username, password=password)
                
                if user is not None:
                    if user.is_active:
                        # Utiliser Django's login()
                        login(request, user)
                        messages.success(request, f"Bienvenue, {user.get_full_name()} !")
                        return redirect_user_by_role(user)
                    else:
                        messages.error(
                            request,
                            "Votre compte n'est pas activé. "
                            "Vérifiez votre email pour le code de vérification."
                        )
                else:
                    messages.error(request, "Email ou mot de passe incorrect.")
            except User.DoesNotExist:
                messages.error(request, "Email ou mot de passe incorrect.")
    else:
        form = UserLoginForm()
    
    return render(request, 'auth/login.html', {'form': form})


@login_required
def user_logout(request):
    """Déconnexion - utilise Django's logout()"""
    logout(request)
    messages.success(request, "Vous avez été déconnecté avec succès.")
    return redirect('core:home')


def password_reset_request(request):
    """Demande de réinitialisation de mot de passe avec OTP"""
    if request.user.is_authenticated:
        return redirect('candidates:dashboard_candidat')
    
    if request.method == 'POST':
        form = PasswordResetRequestForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email']
            try:
                user = User.objects.get(email=email)
                
                # Générer l'OTP
                otp_record = PasswordResetOTP(user=user)
                otp_code = otp_record.generate_otp()  # Génère le code ET définit expires_at
                otp_record.save()
                
                # Envoyer l'email avec OTP (HTML)
                try:
                    subject = 'Code de réinitialisation de mot de passe - Recrutement Intelligent'
                    
                    # Rendre le template HTML
                    html_message = render_to_string('emails/password_reset_otp.html', {
                        'user': user,
                        'otp_code': otp_code,
                    })
                    
                    # Version texte simple
                    plain_message = f"""
                    Bonjour {user.get_full_name()},
                    
                    Vous avez demandé à réinitialiser votre mot de passe.
                    
                    Votre code OTP est : {otp_code}
                    
                    Ce code expire dans 15 minutes.
                    
                    Si vous n'avez pas demandé cette réinitialisation, ignorez cet email.
                    """
                    
                    send_mail(
                        subject,
                        plain_message,
                        getattr(settings, 'DEFAULT_FROM_EMAIL', 'noreply@recrutement.com'),
                        [user.email],
                        html_message=html_message,
                        fail_silently=False,
                    )
                    messages.success(request, "Un code OTP a été envoyé à votre email.")
                    request.session['reset_email'] = email
                    return redirect('accounts:password_reset_verify')
                except Exception as e:
                    messages.error(request, "Erreur lors de l'envoi de l'email. Veuillez réessayer.")
            except User.DoesNotExist:
                # Ne pas révéler si l'email existe (sécurité)
                messages.success(request, "Si cet email existe, un code OTP a été envoyé.")
                return redirect('accounts:password_reset_verify')
    else:
        form = PasswordResetRequestForm()
    
    return render(request, 'auth/password_reset_request.html', {'form': form})


def password_reset_verify(request):
    """Vérification du code OTP"""
    reset_email = request.session.get('reset_email')
    if not reset_email:
        messages.warning(request, "Veuillez d'abord demander une réinitialisation.")
        return redirect('accounts:password_reset_request')
    
    if request.method == 'POST':
        form = PasswordResetOTPForm(request.POST)
        if form.is_valid():
            otp_code = form.cleaned_data['otp_code']
            
            try:
                user = User.objects.get(email=reset_email)
                otp_record = PasswordResetOTP.objects.filter(
                    user=user,
                    otp_code=otp_code,
                    is_used=False
                ).order_by('-created_at').first()
                
                if otp_record and otp_record.is_valid():
                    # OTP valide, stocker l'ID utilisateur en session
                    request.session['reset_user_id'] = user.id
                    otp_record.is_used = True
                    otp_record.save()
                    
                    messages.success(request, "Code OTP vérifié. Définissez votre nouveau mot de passe.")
                    return redirect('accounts:password_reset_confirm')
                else:
                    messages.error(request, "Code OTP invalide ou expiré.")
            except User.DoesNotExist:
                messages.error(request, "Erreur. Veuillez recommencer.")
                return redirect('accounts:password_reset_request')
    else:
        form = PasswordResetOTPForm()
    
    return render(request, 'auth/password_reset_verify.html', {
        'form': form,
        'email': reset_email
    })


def password_reset_confirm(request):
    """Confirmation et définition du nouveau mot de passe"""
    user_id = request.session.get('reset_user_id')
    if not user_id:
        messages.warning(request, "Session expirée. Veuillez recommencer.")
        return redirect('accounts:password_reset_request')
    
    try:
        user = User.objects.get(id=user_id)
    except User.DoesNotExist:
        messages.error(request, "Utilisateur introuvable.")
        return redirect('accounts:password_reset_request')
    
    if request.method == 'POST':
        form = PasswordResetConfirmForm(request.POST)
        if form.is_valid():
            new_password = form.cleaned_data['password1']
            # Utiliser Django's set_password() pour hasher le mot de passe
            user.set_password(new_password)
            user.save()
            
            # Nettoyer la session
            del request.session['reset_user_id']
            if 'reset_email' in request.session:
                del request.session['reset_email']
            
            messages.success(request, "Votre mot de passe a été réinitialisé avec succès !")
            return redirect('accounts:user_login')
    else:
        form = PasswordResetConfirmForm()
    
    return render(request, 'auth/password_reset_confirm.html', {'form': form})


@login_required
def profil_unifie(request):
    """Page unifiée pour gérer le profil, le CV et le mot de passe avec onglets"""
    from candidates.forms import CandidatForm
    from candidates.models import Candidat
    
    # Initialiser les formulaires
    profile_form = UserProfileForm(instance=request.user)
    password_form = UserPasswordChangeForm(request.user)
    candidat = None
    candidat_form = None
    
    # Vérifier si c'est un candidat
    try:
        candidat = request.user.candidat
        candidat_form = CandidatForm(instance=candidat)
    except Candidat.DoesNotExist:
        pass
    
    # Gérer les soumissions POST
    active_tab = request.GET.get('tab', 'profil')
    
    if request.method == 'POST':
        form_type = request.POST.get('form_type')
        
        if form_type == 'profile':
            profile_form = UserProfileForm(request.POST, instance=request.user)
            if profile_form.is_valid():
                profile_form.save()
                messages.success(request, "Votre profil a été mis à jour avec succès !")
                active_tab = 'profil'
        
        elif form_type == 'password':
            password_form = UserPasswordChangeForm(request.user, request.POST)
            if password_form.is_valid():
                password_form.save()
                messages.success(request, "Votre mot de passe a été modifié avec succès !")
                active_tab = 'password'
        
        elif form_type == 'cv' and candidat:
            candidat_form = CandidatForm(request.POST, request.FILES, instance=candidat)
            if candidat_form.is_valid():
                # Vérifier si un nouveau CV a été uploadé
                cv_uploaded = 'cv' in request.FILES and request.FILES['cv']
                
                # Sauvegarder le formulaire
                candidat = candidat_form.save(commit=False)
                candidat.save()
                
                # Si un nouveau CV a été uploadé, extraire les compétences automatiquement
                if cv_uploaded:
                    from candidates.views import extract_skills_from_cv, match_and_add_competences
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
                                f"CV mis à jour avec succès ! {len(competences_ajoutees)} compétence(s) ajoutée(s) automatiquement depuis votre CV."
                            )
                        else:
                            messages.success(request, "CV mis à jour avec succès !")
                    else:
                        messages.success(request, "CV mis à jour avec succès ! (Impossible d'extraire les compétences du CV)")
                else:
                    messages.success(request, "CV mis à jour avec succès !")
                
                active_tab = 'cv'
                # Recharger le formulaire avec les nouvelles données
                candidat_form = CandidatForm(instance=candidat)
    
    context = {
        'profile_form': profile_form,
        'password_form': password_form,
        'candidat_form': candidat_form,
        'candidat': candidat,
        'active_tab': active_tab,
    }
    
    return render(request, 'auth/profil_unifie.html', context)


@login_required
def modifier_profil(request):
    """Modifier le profil utilisateur (nom, prénom, email) - pour candidats et recruteurs"""
    # Rediriger vers la page unifiée
    return redirect('accounts:profil_unifie')


@login_required
def changer_mot_de_passe(request):
    """Changer le mot de passe - pour candidats et recruteurs"""
    # Rediriger vers la page unifiée avec l'onglet mot de passe
    return redirect('accounts:profil_unifie?tab=password')


def google_login(request):
    """Initie l'authentification Google OAuth2 - Uniquement pour les candidats"""
    if request.user.is_authenticated:
        messages.info(request, "Vous êtes déjà connecté.")
        return redirect_user_by_role(request.user)
    
    # Vérifier que les credentials Google sont configurés
    if not settings.GOOGLE_CLIENT_ID or not settings.GOOGLE_CLIENT_SECRET:
        messages.error(request, "L'authentification Google n'est pas configurée.")
        return redirect('accounts:user_login')
    
    # Générer un state pour la sécurité CSRF
    state = secrets.token_urlsafe(32)
    request.session['google_oauth_state'] = state
    request.session['google_oauth_next'] = request.GET.get('next', '')
    
    # Paramètres pour la requête OAuth
    params = {
        'client_id': settings.GOOGLE_CLIENT_ID,
        'redirect_uri': settings.GOOGLE_CALLBACK_URL,
        'response_type': 'code',
        'scope': 'openid email profile',
        'state': state,
        'access_type': 'offline',
        'prompt': 'consent',
    }
    
    # Construire l'URL d'autorisation
    auth_url = f"{settings.GOOGLE_AUTH_URL}?{urllib.parse.urlencode(params)}"
    
    return redirect(auth_url)


def google_callback(request):
    """Gère le callback de Google OAuth2 et crée/connecte l'utilisateur"""
    # Vérifier le state pour la sécurité CSRF
    state = request.GET.get('state')
    stored_state = request.session.get('google_oauth_state')
    
    if not state or state != stored_state:
        messages.error(request, "Erreur de sécurité lors de l'authentification.")
        return redirect('accounts:user_login')
    
    # Supprimer le state de la session
    del request.session['google_oauth_state']
    
    code = request.GET.get('code')
    if not code:
        error = request.GET.get('error', 'Unknown error')
        messages.error(request, f"Erreur lors de l'authentification Google: {error}")
        return redirect('accounts:user_login')
    
    # Échanger le code contre un token d'accès
    try:
        token_data = {
            'code': code,
            'client_id': settings.GOOGLE_CLIENT_ID,
            'client_secret': settings.GOOGLE_CLIENT_SECRET,
            'redirect_uri': settings.GOOGLE_CALLBACK_URL,
            'grant_type': 'authorization_code',
        }
        
        response = requests.post(settings.GOOGLE_TOKEN_URL, data=token_data, timeout=10)
        response.raise_for_status()
        token_info = response.json()
        
        access_token = token_info.get('access_token')
        if not access_token:
            messages.error(request, "Impossible d'obtenir le token d'accès.")
            return redirect('accounts:user_login')
        
        # Obtenir les informations de l'utilisateur
        headers = {'Authorization': f'Bearer {access_token}'}
        user_info_response = requests.get(settings.GOOGLE_USER_INFO_URL, headers=headers, timeout=10)
        user_info_response.raise_for_status()
        user_info = user_info_response.json()
        
        # Extraire les informations
        google_id = user_info.get('id')
        email = user_info.get('email')
        first_name = user_info.get('given_name', '')
        last_name = user_info.get('family_name', '')
        full_name = user_info.get('name', f"{first_name} {last_name}".strip())
        picture = user_info.get('picture', '')
        
        if not email:
            messages.error(request, "Impossible d'obtenir l'email depuis Google.")
            return redirect('accounts:user_login')
        
        # Chercher ou créer l'utilisateur
        user, created = User.objects.get_or_create(
            email=email,
            defaults={
                'username': email,  # Utiliser l'email comme username
                'first_name': first_name,
                'last_name': last_name,
                'is_active': True,
            }
        )
        
        if created:
            # Si l'utilisateur existe déjà mais avec un username différent, mettre à jour
            user.first_name = first_name
            user.last_name = last_name
            user.save()
            messages.success(request, f"Bienvenue {full_name} ! Votre compte a été créé avec Google.")
        else:
            messages.success(request, f"Bienvenue {full_name} !")
        
        # Créer ou mettre à jour le profil candidat AVANT la connexion
        candidat, candidat_created = Candidat.objects.get_or_create(
            user=user,
            defaults={
                'telephone': '',  # À compléter plus tard
                'ville': '',  # À compléter plus tard
                'annees_experience': 0,
                'niveau_etude': 'bac',
                'types_contrat': 'cdi',
            }
        )
        
        # Mettre à jour la photo Google si disponible
        if picture:
            candidat.photo_google = picture
            candidat.save()
        
        # Connecter l'utilisateur APRÈS avoir créé le profil
        # Spécifier explicitement le backend d'authentification
        # C'est crucial pour que Django enregistre correctement l'utilisateur dans la session
        user.backend = 'django.contrib.auth.backends.ModelBackend'
        login(request, user, backend='django.contrib.auth.backends.ModelBackend')
        
        # Récupérer l'URL de redirection AVANT de modifier la session
        next_url = request.session.get('google_oauth_next', '')
        if next_url:
            del request.session['google_oauth_next']
        
        # Forcer la sauvegarde de la session pour garantir la persistance
        # Ceci est crucial pour que l'authentification persiste après la redirection
        request.session.modified = True
        request.session.save()
        
        # SOLUTION: Utiliser une page HTML intermédiaire avec meta-refresh
        # pour donner le temps au cookie de session d'être envoyé au navigateur
        from django.urls import reverse
        dashboard_url = reverse('candidates:dashboard_candidat') if not next_url else next_url
        
        # Créer une réponse HTML qui redirige via JavaScript ET meta-refresh
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <meta http-equiv="refresh" content="0;url={dashboard_url}">
            <title>Redirection...</title>
            <style>
                body {{
                    font-family: Arial, sans-serif;
                    display: flex;
                    justify-content: center;
                    align-items: center;
                    height: 100vh;
                    margin: 0;
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    color: white;
                }}
                .loader {{
                    text-align: center;
                }}
                .spinner {{
                    border: 4px solid rgba(255, 255, 255, 0.3);
                    border-top: 4px solid white;
                    border-radius: 50%;
                    width: 40px;
                    height: 40px;
                    animation: spin 1s linear infinite;
                    margin: 0 auto 20px;
                }}
                @keyframes spin {{
                    0% {{ transform: rotate(0deg); }}
                    100% {{ transform: rotate(360deg); }}
                }}
            </style>
        </head>
        <body>
            <div class="loader">
                <div class="spinner"></div>
                <h2>Connexion réussie !</h2>
                <p>Redirection vers votre dashboard...</p>
            </div>
            <script>
                // Redirection JavaScript (backup si meta-refresh échoue)
                setTimeout(function() {{
                    window.location.href = '{dashboard_url}';
                }}, 100);
            </script>
        </body>
        </html>
        """
        
        from django.http import HttpResponse
        return HttpResponse(html_content)
        
    except requests.exceptions.RequestException as e:
        messages.error(request, f"Erreur lors de la communication avec Google: {str(e)}")
        return redirect('accounts:user_login')
    except Exception as e:
        messages.error(request, f"Une erreur inattendue s'est produite: {str(e)}")
        return redirect('accounts:user_login')
