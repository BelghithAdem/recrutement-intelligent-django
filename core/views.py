from django.shortcuts import render
from recruiters.models import Offre


def home(request):
    """Page d'accueil - Landing page"""
    offres_recentes = Offre.objects.filter(active=True).order_by('-date_creation')[:6]
    context = {
        'offres': offres_recentes
    }
    return render(request, 'core/home.html', context)
