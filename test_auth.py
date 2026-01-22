#!/usr/bin/env python
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.contrib.auth.models import User
from django.contrib.auth import authenticate

# Test 1: Authentification avec username (pour admin Django)
user_by_username = authenticate(username='adem@gmail.com', password='adem123')
if user_by_username:
    print("[OK] Authentification reussie avec username='adem@gmail.com' et password='adem123'")
    print(f"    User: {user_by_username.username}, Email: {user_by_username.email}")
else:
    print("[ERREUR] Authentification echouee avec username")

# Test 2: Verification que l'utilisateur existe et est actif
user = User.objects.filter(username='adem@gmail.com').first()
if user:
    print(f"[OK] Utilisateur trouve: {user.username}")
    print(f"    Is Active: {user.is_active}")
    print(f"    Is Superuser: {user.is_superuser}")
    print(f"    Is Staff: {user.is_staff}")
    
    # Test du mot de passe directement
    if user.check_password('adem123'):
        print("[OK] Le mot de passe est correct")
    else:
        print("[ERREUR] Le mot de passe est incorrect")
else:
    print("[ERREUR] Utilisateur non trouve")
