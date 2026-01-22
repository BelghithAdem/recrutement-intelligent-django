#!/usr/bin/env python
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.contrib.auth.models import User

# Supprimer tous les superusers existants
superusers = User.objects.filter(is_superuser=True)
count = superusers.count()
superusers.delete()
print(f"[OK] {count} superutilisateur(s) supprime(s)")

# Creer un nouveau superutilisateur avec email comme username
# Pour l'admin Django: username = email = 'adem@gmail.com', password = 'adem123'
user = User.objects.create_superuser(
    username='adem@gmail.com',  # Utiliser email comme username pour compatibilite
    email='adem@gmail.com',
    password='adem123'
)
user.first_name = 'Adem'
user.last_name = 'Admin'
user.is_active = True
user.is_superuser = True
user.is_staff = True
user.save()

print(f"[OK] Superutilisateur cree avec succes:")
print(f"  - Username (pour admin Django): {user.username}")
print(f"  - Email: {user.email}")
print(f"  - Password: adem123")
print(f"  - Is Active: {user.is_active}")
print(f"  - Is Superuser: {user.is_superuser}")
print(f"  - Is Staff: {user.is_staff}")
print()
print("Pour se connecter a l'admin Django:")
print("  Username: adem@gmail.com")
print("  Password: adem123")
print()
print("Pour se connecter via l'application web:")
print("  Email: adem@gmail.com")
print("  Password: adem123")
