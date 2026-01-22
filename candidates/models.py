from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator


class Competence(models.Model):
    """Compétences techniques ou soft skills - Modèle partagé"""
    nom = models.CharField(max_length=100, unique=True)
    categorie = models.CharField(max_length=50, choices=[
        ('technique', 'Technique'),
        ('soft_skill', 'Soft Skill'),
        ('langue', 'Langue'),
    ])
    
    def __str__(self):
        return self.nom
    
    class Meta:
        verbose_name_plural = "Compétences"


class Candidat(models.Model):
    """Profil candidat"""
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    telephone = models.CharField(max_length=20)
    ville = models.CharField(max_length=100)
    
    # Parcours
    annees_experience = models.IntegerField(
        default=0,
        validators=[MinValueValidator(0)]
    )
    niveau_etude = models.CharField(max_length=50, choices=[
        ('bac', 'Bac'),
        ('bac+2', 'Bac+2'),
        ('bac+3', 'Bac+3/Licence'),
        ('bac+5', 'Bac+5/Master'),
        ('doctorat', 'Doctorat'),
    ])
    
    # Fichiers
    cv = models.FileField(upload_to='cvs/', blank=True, null=True)
    photo = models.ImageField(upload_to='photos/', blank=True, null=True)
    photo_google = models.URLField(blank=True, null=True, help_text="URL de la photo de profil Google")
    
    # Compétences
    competences = models.ManyToManyField(Competence, related_name='candidats')
    
    # Préférences
    salaire_min = models.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        blank=True, 
        null=True
    )
    types_contrat = models.CharField(max_length=100, choices=[
        ('cdi', 'CDI'),
        ('cdd', 'CDD'),
        ('stage', 'Stage'),
        ('freelance', 'Freelance'),
    ])
    
    disponibilite = models.DateField(blank=True, null=True)
    bio = models.TextField(blank=True)
    
    date_creation = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.user.get_full_name()} - {self.ville}"
    
    class Meta:
        verbose_name_plural = "Candidats"


class Candidature(models.Model):
    """Candidature d'un candidat à une offre"""
    candidat = models.ForeignKey(
        Candidat, 
        on_delete=models.CASCADE,
        related_name='candidatures'
    )
    # Reference to Offre in recruiters app using string reference
    offre = models.ForeignKey(
        'recruiters.Offre',
        on_delete=models.CASCADE,
        related_name='candidatures'
    )
    
    # Matching
    score_match = models.IntegerField(
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        help_text="Score de compatibilité en %"
    )
    
    # Statut
    statut = models.CharField(max_length=50, choices=[
        ('en_attente', 'En attente'),
        ('vue', 'Vue'),
        ('retenue', 'Retenue'),
        ('entretien', 'Entretien'),
        ('acceptee', 'Acceptée'),
        ('refusee', 'Refusée'),
    ], default='en_attente')
    
    lettre_motivation = models.TextField(blank=True)
    
    date_candidature = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)
    
    notes_recruteur = models.TextField(blank=True)
    
    def __str__(self):
        return f"{self.candidat.user.get_full_name()} -> {self.offre.titre}"
    
    class Meta:
        verbose_name_plural = "Candidatures"
        ordering = ['-score_match', '-date_candidature']
        unique_together = ['candidat', 'offre']  # Un candidat ne peut postuler qu'une fois par offre
