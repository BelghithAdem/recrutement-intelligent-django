from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta
import secrets
import random


class EmailVerificationToken(models.Model):
    """Token pour la vérification d'email lors de l'inscription"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='verification_tokens')
    token = models.CharField(max_length=64, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()
    is_used = models.BooleanField(default=False)
    
    def __str__(self):
        return f"Verification token for {self.user.email}"
    
    def is_valid(self):
        """Vérifie si le token est valide"""
        return not self.is_used and timezone.now() < self.expires_at
    
    def generate_token(self):
        """Génère un token unique"""
        self.token = secrets.token_urlsafe(32)
        self.expires_at = timezone.now() + timedelta(hours=24)
        return self.token
    
    class Meta:
        ordering = ['-created_at']


class EmailVerificationOTP(models.Model):
    """OTP pour la vérification d'email lors de l'inscription"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='email_verification_otps')
    otp_code = models.CharField(max_length=6)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()
    is_used = models.BooleanField(default=False)
    
    def __str__(self):
        return f"Email verification OTP for {self.user.email} - {self.otp_code}"
    
    def is_valid(self):
        """Vérifie si l'OTP est valide"""
        return not self.is_used and timezone.now() < self.expires_at
    
    def generate_otp(self):
        """Génère un code OTP à 6 chiffres"""
        self.otp_code = str(random.randint(100000, 999999))
        self.expires_at = timezone.now() + timedelta(minutes=15)
        return self.otp_code
    
    class Meta:
        ordering = ['-created_at']


class PasswordResetOTP(models.Model):
    """OTP pour la réinitialisation de mot de passe"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='password_reset_otps')
    otp_code = models.CharField(max_length=6)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()
    is_used = models.BooleanField(default=False)
    
    def __str__(self):
        return f"OTP for {self.user.email} - {self.otp_code}"
    
    def is_valid(self):
        """Vérifie si l'OTP est valide"""
        return not self.is_used and timezone.now() < self.expires_at
    
    def generate_otp(self):
        """Génère un code OTP à 6 chiffres"""
        self.otp_code = str(random.randint(100000, 999999))
        self.expires_at = timezone.now() + timedelta(minutes=15)
        return self.otp_code
    
    class Meta:
        ordering = ['-created_at']
