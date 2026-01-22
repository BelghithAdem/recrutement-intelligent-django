from django.urls import path
from . import views

app_name = 'recruiters'

urlpatterns = [
    path('offres/', views.liste_offres, name='liste_offres'),
    path('offres/<int:offre_id>/', views.detail_offre, name='detail_offre'),
    path('dashboard/', views.dashboard_recruteur, name='dashboard_recruteur'),
    path('offres/<int:offre_id>/candidatures/', views.candidatures_offre, name='candidatures_offre'),
    path('candidatures/<int:candidature_id>/accepter/', views.accepter_candidature, name='accepter_candidature'),
    path('candidatures/<int:candidature_id>/refuser/', views.refuser_candidature, name='refuser_candidature'),
    path('candidatures/<int:candidature_id>/changer-statut/', views.changer_statut_candidature, name='changer_statut_candidature'),
    path('creer-offre/', views.creer_offre, name='creer_offre'),
    path('modifier-offre/<int:offre_id>/', views.modifier_offre, name='modifier_offre'),
    path('recommendation/', views.recommendation_recruteur, name='recommendation'),
]

