from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('auth/', include('accounts.urls')),  # URLs d'authentification
    path('', include('core.urls')),  # URLs principales (landing pages)
    path('candidates/', include('candidates.urls')),  # URLs candidats
    path('recruiters/', include('recruiters.urls')),  # URLs recruteurs
]

# Servir les fichiers media en développement
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)