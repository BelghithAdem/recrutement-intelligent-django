from django.contrib import admin
from .models import Offre


@admin.register(Offre)
class OffreAdmin(admin.ModelAdmin):
    list_display = ['titre', 'entreprise', 'ville', 'type_contrat', 'active', 'date_creation']
    list_filter = ['active', 'type_contrat', 'ville', 'niveau_etude_min']
    search_fields = ['titre', 'entreprise', 'description']
    filter_horizontal = ['competences_requises']
    readonly_fields = ['date_creation', 'date_modification']
    date_hierarchy = 'date_creation'
    
    fieldsets = (
        ('Informations générales', {
            'fields': ('recruteur', 'titre', 'entreprise', 'ville')
        }),
        ('Description', {
            'fields': ('description', 'missions', 'profil_recherche')
        }),
        ('Critères', {
            'fields': (
                'type_contrat', 
                'annees_experience_min', 
                'annees_experience_max',
                'niveau_etude_min',
                'salaire_min',
                'salaire_max'
            )
        }),
        ('Compétences', {
            'fields': ('competences_requises',)
        }),
        ('Statut', {
            'fields': ('active', 'date_limite')
        }),
        ('Dates', {
            'fields': ('date_creation', 'date_modification'),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['activer_offres', 'desactiver_offres']
    
    def activer_offres(self, request, queryset):
        updated = queryset.update(active=True)
        self.message_user(request, f"{updated} offre(s) activée(s).")
    activer_offres.short_description = "Activer les offres sélectionnées"
    
    def desactiver_offres(self, request, queryset):
        updated = queryset.update(active=False)
        self.message_user(request, f"{updated} offre(s) désactivée(s).")
    desactiver_offres.short_description = "Désactiver les offres sélectionnées"
