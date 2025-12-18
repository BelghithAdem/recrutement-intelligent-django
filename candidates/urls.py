from django.urls import path
from . import views

app_name = 'candidates'

urlpatterns = [
    path('creer-profil/', views.creer_profil, name='creer_profil'),
    path('modifier-profil/', views.modifier_profil, name='modifier_profil'),
    path('dashboard/', views.dashboard_candidat, name='dashboard_candidat'),
    path('mes-candidatures/', views.mes_candidatures, name='mes_candidatures'),
    path('postuler/<int:offre_id>/', views.postuler, name='postuler'),
]

