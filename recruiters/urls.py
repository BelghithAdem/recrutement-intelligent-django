from django.urls import path
from . import views

app_name = 'recruiters'

urlpatterns = [
    path('offres/', views.liste_offres, name='liste_offres'),
    path('offres/<int:offre_id>/', views.detail_offre, name='detail_offre'),
    path('dashboard/', views.dashboard_recruteur, name='dashboard_recruteur'),
    path('offres/<int:offre_id>/candidatures/', views.candidatures_offre, name='candidatures_offre'),
    path('creer-offre/', views.creer_offre, name='creer_offre'),
    path('modifier-offre/<int:offre_id>/', views.modifier_offre, name='modifier_offre'),
]

