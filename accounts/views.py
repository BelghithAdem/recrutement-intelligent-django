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
from datetime import timedelta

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
def modifier_profil(request):
    """Modifier le profil utilisateur (nom, prénom, email) - pour candidats et recruteurs"""
    if request.method == 'POST':
        form = UserProfileForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Votre profil a été mis à jour avec succès !")
            # Rediriger selon le rôle
            if hasattr(request.user, 'candidat'):
                return redirect('candidates:dashboard_candidat')
            else:
                return redirect('recruiters:dashboard_recruteur')
    else:
        form = UserProfileForm(instance=request.user)
    
    return render(request, 'auth/modifier_profil.html', {'form': form})


@login_required
def changer_mot_de_passe(request):
    """Changer le mot de passe - pour candidats et recruteurs"""
    if request.method == 'POST':
        form = UserPasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Votre mot de passe a été modifié avec succès !")
            # Rediriger selon le rôle
            if hasattr(request.user, 'candidat'):
                return redirect('candidates:dashboard_candidat')
            else:
                return redirect('recruiters:dashboard_recruteur')
    else:
        form = UserPasswordChangeForm(request.user)
    
    return render(request, 'auth/changer_mot_de_passe.html', {'form': form})
