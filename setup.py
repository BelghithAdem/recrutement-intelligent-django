#!/usr/bin/env python
"""
Script de configuration initiale pour le projet Recrutement Intelligent
Ce script initialise une base de données fraîche et crée un superutilisateur
Usage: python setup.py
"""
import os
import sys
import django

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.core.management import call_command
from django.contrib.auth.models import User
from django.db import connection

def setup_database():
    """Initialise une base de données fraîche"""
    print("=" * 60)
    print("Configuration de la base de données")
    print("=" * 60)
    
    # Supprimer l'ancienne base de données si elle existe
    db_path = 'db.sqlite3'
    if os.path.exists(db_path):
        print(f"\n⚠️  Suppression de l'ancienne base de données ({db_path})...")
        os.remove(db_path)
        print("✅ Base de données supprimée")
    
    # Appliquer les migrations
    print("\n📦 Application des migrations...")
    call_command('migrate', verbosity=1)
    print("✅ Migrations appliquées")
    
    # Créer un superutilisateur
    print("\n👤 Création du superutilisateur...")
    print("(Vous pouvez utiliser les valeurs par défaut ou créer votre propre compte)")
    
    # Vérifier si un superutilisateur existe déjà
    if User.objects.filter(is_superuser=True).exists():
        print("⚠️  Un superutilisateur existe déjà. Souhaitez-vous en créer un autre ?")
        response = input("Créer un nouveau superutilisateur ? (o/n): ").lower()
        if response != 'o':
            print("✅ Utilisation du superutilisateur existant")
            return
    
    # Créer le superutilisateur
    try:
        call_command('createsuperuser', interactive=True)
        print("✅ Superutilisateur créé avec succès")
    except KeyboardInterrupt:
        print("\n⚠️  Création du superutilisateur annulée")
        print("Vous pouvez créer un superutilisateur plus tard avec: python manage.py createsuperuser")
    except Exception as e:
        print(f"⚠️  Erreur lors de la création du superutilisateur: {e}")
        print("Vous pouvez créer un superutilisateur plus tard avec: python manage.py createsuperuser")
    
    # Optionnel: Charger des données de test
    print("\n📊 Souhaitez-vous charger des données de test ?")
    print("(Cela créera des candidats, recruteurs, offres d'emploi, etc.)")
    response = input("Charger les données de test ? (o/n): ").lower()
    
    if response == 'o':
        print("\n📦 Chargement des données de test...")
        try:
            call_command('seed_data')
            print("✅ Données de test chargées avec succès")
        except Exception as e:
            print(f"⚠️  Erreur lors du chargement des données: {e}")
    
    print("\n" + "=" * 60)
    print("✅ Configuration terminée avec succès !")
    print("=" * 60)
    print("\n📝 Prochaines étapes:")
    print("   1. Vérifiez que votre fichier .env est configuré")
    print("   2. Lancez le serveur: python manage.py runserver")
    print("   3. Accédez à l'application: http://127.0.0.1:8000/")
    print("   4. Accédez à l'admin: http://127.0.0.1:8000/admin/")
    print()

if __name__ == '__main__':
    try:
        setup_database()
    except KeyboardInterrupt:
        print("\n\n⚠️  Configuration interrompue par l'utilisateur")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Erreur lors de la configuration: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

