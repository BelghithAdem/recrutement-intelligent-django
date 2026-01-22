from django import forms
from .models import Offre
from candidates.models import Competence


class OffreForm(forms.ModelForm):
    # Champ personnalisé pour les compétences (saisie manuelle)
    competences_text = forms.CharField(
        required=False,
        widget=forms.HiddenInput(),
        help_text='Compétences séparées par des virgules'
    )
    
    class Meta:
        model = Offre
        fields = [
            'titre',
            'entreprise',
            'ville',
            'description',
            'missions',
            'profil_recherche',
            'type_contrat',
            'annees_experience_min',
            'annees_experience_max',
            'niveau_etude_min',
            'salaire_min',
            'salaire_max',
            'active',
            'date_limite',
        ]
        widgets = {
            'titre': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ex: Développeur Python Senior'
            }),
            'entreprise': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ex: TechCorp'
            }),
            'ville': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ex: Tunis'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 6,
                'placeholder': 'Description détaillée du poste...'
            }),
            'missions': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 5,
                'placeholder': 'Liste des missions principales...'
            }),
            'profil_recherche': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 5,
                'placeholder': 'Profil idéal recherché...'
            }),
            'type_contrat': forms.Select(attrs={
                'class': 'form-control'
            }),
            'annees_experience_min': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '0',
                'max': '50'
            }),
            'annees_experience_max': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '0',
                'max': '50'
            }),
            'niveau_etude_min': forms.Select(attrs={
                'class': 'form-control'
            }),
            'salaire_min': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'placeholder': 'Ex: 1500'
            }),
            'salaire_max': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'placeholder': 'Ex: 3000'
            }),
            'active': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            }),
            'date_limite': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
        }
        labels = {
            'titre': 'Titre du poste *',
            'entreprise': 'Entreprise *',
            'ville': 'Ville *',
            'description': 'Description *',
            'missions': 'Missions *',
            'profil_recherche': 'Profil recherché *',
            'type_contrat': 'Type de contrat *',
            'annees_experience_min': 'Années d\'expérience minimum *',
            'annees_experience_max': 'Années d\'expérience maximum',
            'niveau_etude_min': 'Niveau d\'études minimum *',
            'salaire_min': 'Salaire minimum (DT)',
            'salaire_max': 'Salaire maximum (DT)',
            'competences_text': 'Compétences requises',
            'active': 'Offre active',
            'date_limite': 'Date limite de candidature',
        }
        help_texts = {
            'competences_text': 'Tapez les compétences et appuyez sur Entrée pour les ajouter',
            'date_limite': 'Date limite pour postuler (optionnel)',
        }
    
    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        
        # Si on modifie une offre existante, pré-remplir les compétences
        if self.instance and self.instance.pk:
            competences = self.instance.competences_requises.all()
            competences_list = [comp.nom for comp in competences]
            self.fields['competences_text'].initial = ','.join(competences_list)
        
        # Add CSS classes to all fields
        for field_name, field in self.fields.items():
            if field_name not in ['competences_text', 'active']:
                if hasattr(field.widget, 'attrs'):
                    field.widget.attrs.update({'class': 'form-control'})

