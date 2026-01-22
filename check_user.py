#!/usr/bin/env python
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.contrib.auth.models import User
from django.contrib.auth import authenticate

# Vérifier l'utilisateur
user = User.objects.filter(username='adem').first()

if user:
    print(f"[OK] Utilisateur trouve:")
    print(f"  - Username: {user.username}")
    print(f"  - Email: {user.email}")
    print(f"  - Is Active: {user.is_active}")
    print(f"  - Is Superuser: {user.is_superuser}")
    print(f"  - Is Staff: {user.is_staff}")
    print()
    
    # Tester l'authentification
    auth = authenticate(username='adem', password='adem123')
    if auth:
        print("[OK] Authentification reussie avec username='adem' et password='adem123'")
    else:
        print("[ERREUR] Authentification echouee avec username='adem' et password='adem123'")
        print("  Reinitialisation du mot de passe...")
        user.set_password('adem123')
        user.is_active = True
        user.is_superuser = True
        user.is_staff = True
        user.save()
        print("  [OK] Mot de passe reinitialise")
        
        # Tester a nouveau
        auth = authenticate(username='adem', password='adem123')
        if auth:
            print("[OK] Authentification reussie apres reinitialisation")
        else:
            print("[ERREUR] Authentification echouee apres reinitialisation")
else:
    print("[ERREUR] Utilisateur 'adem' non trouve")
    print("Creation du superutilisateur...")
    user = User.objects.create_superuser('adem', 'adem@gmail.com', 'adem123')
    print(f"[OK] Superutilisateur cree: {user.username} ({user.email})")
