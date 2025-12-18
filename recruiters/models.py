from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator


# Import Competence from candidates app using string reference


class Offre(models.Model):
    """Offre d'emploi"""
    recruteur = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        related_name='offres'
    )
    
    titre = models.CharField(max_length=200)
    entreprise = models.CharField(max_length=200)
    ville = models.CharField(max_length=100)
    
    description = models.TextField()
    missions = models.TextField()
    profil_recherche = models.TextField()
    
    # Critères
    type_contrat = models.CharField(max_length=50, choices=[
        ('cdi', 'CDI'),
        ('cdd', 'CDD'),
        ('stage', 'Stage'),
        ('freelance', 'Freelance'),
    ])
    
    annees_experience_min = models.IntegerField(
        default=0,
        validators=[MinValueValidator(0)]
    )
    annees_experience_max = models.IntegerField(
        blank=True, 
        null=True,
        validators=[MinValueValidator(0)]
    )
    
    niveau_etude_min = models.CharField(max_length=50, choices=[
        ('bac', 'Bac'),
        ('bac+2', 'Bac+2'),
        ('bac+3', 'Bac+3/Licence'),
        ('bac+5', 'Bac+5/Master'),
        ('doctorat', 'Doctorat'),
    ])
    
    salaire_min = models.DecimalField(
        max_digits=10, 
        decimal_places=2,
        blank=True,
        null=True
    )
    salaire_max = models.DecimalField(
        max_digits=10, 
        decimal_places=2,
        blank=True,
        null=True
    )
    
    # Compétences requises - Reference to Competence in candidates app
    competences_requises = models.ManyToManyField(
        'candidates.Competence',
        related_name='offres'
    )
    
    # Statut
    active = models.BooleanField(default=True)
    date_limite = models.DateField(blank=True, null=True)
    
    date_creation = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.titre} - {self.entreprise}"
    
    class Meta:
        verbose_name_plural = "Offres"
        ordering = ['-date_creation']
