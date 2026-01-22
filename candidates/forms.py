from django import forms
from .models import Candidat, Competence


class CandidatForm(forms.ModelForm):
    class Meta:
        model = Candidat
        fields = [
            'telephone',
            'ville',
            'annees_experience',
            'niveau_etude',
            'types_contrat',
            'cv',
            'photo',
            'bio',
            'salaire_min',
            'disponibilite',
        ]
        widgets = {
            'telephone': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ex: +216 12 345 678'
            }),
            'ville': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ex: Tunis'
            }),
            'annees_experience': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '0',
                'max': '50'
            }),
            'niveau_etude': forms.Select(attrs={
                'class': 'form-control'
            }),
            'types_contrat': forms.Select(attrs={
                'class': 'form-control'
            }),
            'cv': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': '.pdf,.doc,.docx'
            }),
            'photo': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': 'image/*'
            }),
            'bio': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 5,
                'placeholder': 'Parlez-nous de vous, de vos expériences, de vos objectifs professionnels...'
            }),
            'salaire_min': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '0',
                'step': '0.01',
                'placeholder': 'Ex: 1500.00'
            }),
            'disponibilite': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
        }
        labels = {
            'telephone': 'Téléphone',
            'ville': 'Ville',
            'annees_experience': 'Années d\'expérience',
            'niveau_etude': 'Niveau d\'études',
            'types_contrat': 'Type de contrat souhaité',
            'cv': 'CV (PDF recommandé)',
            'photo': 'Photo de profil',
            'bio': 'Biographie / À propos de moi',
            'salaire_min': 'Salaire minimum souhaité (TND)',
            'disponibilite': 'Date de disponibilité',
        }
        help_texts = {
            'cv': 'Téléchargez votre CV au format PDF (max 5MB). Les compétences seront extraites automatiquement depuis votre CV.',
            'photo': 'Photo de profil (format JPG, PNG - max 2MB)',
            'bio': 'Décrivez votre parcours, vos compétences et vos objectifs professionnels',
            'salaire_min': 'Salaire minimum que vous souhaitez (optionnel)',
            'disponibilite': 'Date à partir de laquelle vous êtes disponible (optionnel)',
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Make some fields optional
        self.fields['cv'].required = False
        self.fields['photo'].required = False
        self.fields['bio'].required = False
        self.fields['salaire_min'].required = False
        self.fields['disponibilite'].required = False
        # Add CSS classes to all fields
        for field_name, field in self.fields.items():
            field.widget.attrs.update({'class': 'form-control'})

