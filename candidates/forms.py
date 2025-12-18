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
            'competences',
            'cv',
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
            'competences': forms.CheckboxSelectMultiple(attrs={
                'class': 'form-check-input'
            }),
            'cv': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': '.pdf,.doc,.docx'
            }),
        }
        labels = {
            'telephone': 'Téléphone',
            'ville': 'Ville',
            'annees_experience': 'Années d\'expérience',
            'niveau_etude': 'Niveau d\'études',
            'types_contrat': 'Type de contrat souhaité',
            'competences': 'Compétences',
            'cv': 'CV (PDF recommandé)',
        }
        help_texts = {
            'competences': 'Sélectionnez toutes les compétences qui vous correspondent',
            'cv': 'Téléchargez votre CV au format PDF (max 5MB)',
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Make competences queryset available
        self.fields['competences'].queryset = Competence.objects.all().order_by('categorie', 'nom')
        # Add CSS classes to all fields
        for field_name, field in self.fields.items():
            if field_name != 'competences':
                field.widget.attrs.update({'class': 'form-control'})

