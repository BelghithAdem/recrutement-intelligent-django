"""
Context processors pour rendre certaines données disponibles dans tous les templates
"""
from recruiters.models import Offre


def user_context(request):
    """Ajoute des informations sur l'utilisateur dans le contexte"""
    context = {}
    
    if request.user.is_authenticated:
        # Vérifier si l'utilisateur est un recruteur (a créé au moins une offre)
        context['is_recruteur'] = Offre.objects.filter(recruteur=request.user).exists()
        context['total_offres_recruteur'] = Offre.objects.filter(recruteur=request.user).count()
    
    return context

