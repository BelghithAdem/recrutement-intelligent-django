#!/bin/bash
# Script de configuration pour Linux/Mac
# Usage: bash setup.sh

echo "============================================================"
echo "Configuration de Recrutement Intelligent"
echo "============================================================"

# Vérifier que Python est installé
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 n'est pas installé. Veuillez l'installer d'abord."
    exit 1
fi

# Vérifier que l'environnement virtuel existe
if [ ! -d "venv" ]; then
    echo "📦 Création de l'environnement virtuel..."
    python3 -m venv venv
fi

# Activer l'environnement virtuel
echo "🔧 Activation de l'environnement virtuel..."
source venv/bin/activate

# Installer les dépendances
echo "📦 Installation des dépendances..."
pip install --upgrade pip
pip install django==5.2.9

# Vérifier que le fichier .env existe
if [ ! -f ".env" ]; then
    echo "⚠️  Le fichier .env n'existe pas. Veuillez le créer avec vos credentials."
    echo "   Voir ENV_SETUP.md pour plus d'informations."
    exit 1
fi

# Exécuter le script de configuration
echo "🚀 Configuration de la base de données..."
python setup.py

echo ""
echo "✅ Configuration terminée !"
echo "Pour lancer l'application: python manage.py runserver"

