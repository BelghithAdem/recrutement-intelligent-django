from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import User
from .models import EmailVerificationOTP, PasswordResetOTP, EmailVerificationToken


@admin.register(EmailVerificationToken)
class EmailVerificationTokenAdmin(admin.ModelAdmin):
    list_display = ['user', 'token', 'is_used', 'created_at', 'expires_at']
    list_filter = ['is_used', 'created_at', 'expires_at']
    search_fields = ['user__email', 'user__username', 'token']
    readonly_fields = ['created_at', 'expires_at', 'token']
    date_hierarchy = 'created_at'
    
    fieldsets = (
        ('Informations', {
            'fields': ('user', 'token', 'is_used')
        }),
        ('Dates', {
            'fields': ('created_at', 'expires_at'),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['marquer_comme_utilise', 'marquer_comme_non_utilise']
    
    def marquer_comme_utilise(self, request, queryset):
        updated = queryset.update(is_used=True)
        self.message_user(request, f"{updated} token(s) marqué(s) comme utilisé(s).")
    marquer_comme_utilise.short_description = "Marquer comme utilisé"
    
    def marquer_comme_non_utilise(self, request, queryset):
        updated = queryset.update(is_used=False)
        self.message_user(request, f"{updated} token(s) marqué(s) comme non utilisé(s).")
    marquer_comme_non_utilise.short_description = "Marquer comme non utilisé"


@admin.register(EmailVerificationOTP)
class EmailVerificationOTPAdmin(admin.ModelAdmin):
    list_display = ['user', 'otp_code', 'is_used', 'created_at', 'expires_at']
    list_filter = ['is_used', 'created_at', 'expires_at']
    search_fields = ['user__email', 'user__username', 'otp_code']
    readonly_fields = ['created_at', 'expires_at', 'otp_code']
    date_hierarchy = 'created_at'
    
    fieldsets = (
        ('Informations', {
            'fields': ('user', 'otp_code', 'is_used')
        }),
        ('Dates', {
            'fields': ('created_at', 'expires_at'),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['marquer_comme_utilise', 'marquer_comme_non_utilise']
    
    def marquer_comme_utilise(self, request, queryset):
        updated = queryset.update(is_used=True)
        self.message_user(request, f"{updated} OTP(s) marqué(s) comme utilisé(s).")
    marquer_comme_utilise.short_description = "Marquer comme utilisé"
    
    def marquer_comme_non_utilise(self, request, queryset):
        updated = queryset.update(is_used=False)
        self.message_user(request, f"{updated} OTP(s) marqué(s) comme non utilisé(s).")
    marquer_comme_non_utilise.short_description = "Marquer comme non utilisé"


@admin.register(PasswordResetOTP)
class PasswordResetOTPAdmin(admin.ModelAdmin):
    list_display = ['user', 'otp_code', 'is_used', 'created_at', 'expires_at']
    list_filter = ['is_used', 'created_at', 'expires_at']
    search_fields = ['user__email', 'user__username', 'otp_code']
    readonly_fields = ['created_at', 'expires_at', 'otp_code']
    date_hierarchy = 'created_at'
    
    fieldsets = (
        ('Informations', {
            'fields': ('user', 'otp_code', 'is_used')
        }),
        ('Dates', {
            'fields': ('created_at', 'expires_at'),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['marquer_comme_utilise', 'marquer_comme_non_utilise']
    
    def marquer_comme_utilise(self, request, queryset):
        updated = queryset.update(is_used=True)
        self.message_user(request, f"{updated} OTP(s) marqué(s) comme utilisé(s).")
    marquer_comme_utilise.short_description = "Marquer comme utilisé"
    
    def marquer_comme_non_utilise(self, request, queryset):
        updated = queryset.update(is_used=False)
        self.message_user(request, f"{updated} OTP(s) marqué(s) comme non utilisé(s).")
    marquer_comme_non_utilise.short_description = "Marquer comme non utilisé"


# Améliorer l'admin User pour inclure les informations des profils
class UserAdmin(BaseUserAdmin):
    list_display = BaseUserAdmin.list_display + ('is_candidat', 'is_recruteur', 'date_joined')
    list_filter = BaseUserAdmin.list_filter + ('is_staff', 'is_superuser', 'date_joined')
    
    def is_candidat(self, obj):
        return hasattr(obj, 'candidat')
    is_candidat.boolean = True
    is_candidat.short_description = 'Candidat'
    
    def is_recruteur(self, obj):
        return obj.offres.exists() if hasattr(obj, 'offres') else False
    is_recruteur.boolean = True
    is_recruteur.short_description = 'Recruteur'


# Désenregistrer l'admin User par défaut et réenregistrer avec notre version améliorée
admin.site.unregister(User)
admin.site.register(User, UserAdmin)
