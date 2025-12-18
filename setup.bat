@echo off
REM Script de configuration pour Windows
REM Usage: setup.bat

echo ============================================================
echo Configuration de Recrutement Intelligent
echo ============================================================

REM Vérifier que Python est installé
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python n'est pas installé. Veuillez l'installer d'abord.
    pause
    exit /b 1
)

REM Vérifier que l'environnement virtuel existe
if not exist "venv" (
    echo 📦 Création de l'environnement virtuel...
    python -m venv venv
)

REM Activer l'environnement virtuel
echo 🔧 Activation de l'environnement virtuel...
call venv\Scripts\activate.bat

REM Installer les dépendances
echo 📦 Installation des dépendances...
python -m pip install --upgrade pip
pip install django==5.2.9

REM Vérifier que le fichier .env existe
if not exist ".env" (
    echo ⚠️  Le fichier .env n'existe pas. Veuillez le créer avec vos credentials.
    echo    Voir ENV_SETUP.md pour plus d'informations.
    pause
    exit /b 1
)

REM Exécuter le script de configuration
echo 🚀 Configuration de la base de données...
python setup.py

echo.
echo ✅ Configuration terminée !
echo Pour lancer l'application: python manage.py runserver
pause

