# Recrutement Intelligent - Django

Une plateforme intelligente de recrutement développée avec Django, permettant aux candidats de rechercher des offres d'emploi et aux recruteurs de publier et gérer leurs offres.

![Application Screenshot](core/img/image.png)

## 📋 Description

Recrutement Intelligent est une application web complète de gestion de recrutement qui offre :
- **Pour les candidats** : Recherche d'offres d'emploi, création de profil, candidature en ligne
- **Pour les recruteurs** : Publication d'offres, gestion des candidatures, tableau de bord
- **Système d'authentification** : Inscription, connexion, vérification par email (OTP), réinitialisation de mot de passe

## ✨ Fonctionnalités

### Candidats
- Recherche d'offres par mot-clé, ville et type de contrat
- Création et gestion de profil candidat
- Candidature en ligne aux offres
- Suivi des candidatures
- Tableau de bord personnel

### Recruteurs
- Publication et gestion d'offres d'emploi
- Visualisation des candidatures reçues
- Tableau de bord recruteur
- Détails des offres publiées

### Authentification
- Inscription avec vérification email (OTP)
- Connexion sécurisée
- Réinitialisation de mot de passe par OTP
- Modification de profil
- Changement de mot de passe

## 🛠️ Technologies Utilisées

- **Backend** : Django 5.2.9
- **Base de données** : SQLite3
- **Frontend** : HTML, CSS, JavaScript (Bootstrap)
- **Email** : Mailtrap (pour les tests)

## 📦 Prérequis

Avant de commencer, assurez-vous d'avoir installé :

- Python 3.8 ou supérieur
- pip (gestionnaire de paquets Python)
- Git (optionnel, pour cloner le projet)

## 🚀 Installation

### 1. Cloner le projet (ou télécharger le code source)

```bash
git clone <url-du-repo>
cd recrutement-intelligent-django
```

### 2. Créer un environnement virtuel

**Sur Windows :**
```bash
python -m venv venv
venv\Scripts\activate
```

**Sur Linux/Mac :**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Installer les dépendances

```bash
pip install django==5.2.9
```

Ou si vous avez un fichier `requirements.txt` :
```bash
pip install -r requirements.txt
```

### 4. Configurer la base de données et créer un superutilisateur

**Option A - Script de configuration automatique (Recommandé) :**

**Sur Windows :**
```bash
setup.bat
```

**Sur Linux/Mac :**
```bash
bash setup.sh
```

**Ou manuellement avec Python :**
```bash
python setup.py
```

Le script va :
- Créer une base de données fraîche (aucune donnée existante)
- Appliquer les migrations
- Vous permettre de créer un superutilisateur
- Optionnellement charger des données de test

**Option B - Configuration manuelle :**

```bash
# Appliquer les migrations
python manage.py migrate

# Créer un superutilisateur
python manage.py createsuperuser

# Charger des données de test (optionnel)
python manage.py seed_data
```

**⚠️ Important :** La base de données `db.sqlite3` n'est **PAS** incluse dans le repository. Chaque développeur doit créer sa propre base de données locale.

## ▶️ Lancer l'application

### Mode développement

```bash
python manage.py runserver
```

L'application sera accessible à l'adresse : **http://127.0.0.1:8000/**

### Accéder à l'interface d'administration Django

1. Lancez le serveur : `python manage.py runserver`
2. Accédez à : **http://127.0.0.1:8000/admin/**
3. Connectez-vous avec les identifiants du superutilisateur créé

## 📁 Structure du Projet

```
recrutement-intelligent-django/
│
├── accounts/              # Application d'authentification
│   ├── models.py         # Modèles utilisateur et OTP
│   ├── views.py          # Vues d'authentification
│   ├── forms.py          # Formulaires d'inscription/connexion
│   ├── urls.py           # URLs d'authentification
│   └── templates/        # Templates HTML pour l'auth
│
├── candidates/            # Application candidats
│   ├── models.py         # Modèles candidat et candidature
│   ├── views.py          # Vues candidat
│   ├── forms.py          # Formulaires candidat
│   ├── urls.py           # URLs candidats
│   └── templates/        # Templates candidats
│
├── recruiters/           # Application recruteurs
│   ├── models.py         # Modèles recruteur et offre
│   ├── views.py          # Vues recruteur
│   ├── forms.py          # Formulaires recruteur
│   ├── urls.py           # URLs recruteurs
│   └── templates/        # Templates recruteurs
│
├── core/                 # Application principale
│   ├── models.py         # Modèles de base (Job, etc.)
│   ├── views.py          # Vues principales (home, recherche)
│   ├── urls.py           # URLs principales
│   ├── templates/        # Templates de base
│   └── img/              # Images (screenshots, etc.)
│
├── config/               # Configuration Django
│   ├── settings.py       # Paramètres du projet
│   ├── urls.py           # URLs principales
│   ├── wsgi.py           # Configuration WSGI
│   └── asgi.py           # Configuration ASGI
│
├── manage.py             # Script de gestion Django
├── db.sqlite3            # Base de données SQLite
└── README.md             # Ce fichier
```

## 🔐 Configuration Email

L'application utilise Mailtrap pour les tests d'email. La configuration se trouve dans `config/settings.py`.

**Pour la production**, modifiez les paramètres suivants dans `config/settings.py` :
- `EMAIL_HOST`
- `EMAIL_PORT`
- `EMAIL_HOST_USER`
- `EMAIL_HOST_PASSWORD`

## 📝 URLs Principales

- **Accueil** : `/`
- **Recherche d'offres** : `/`
- **Inscription** : `/auth/register/`
- **Connexion** : `/auth/login/`
- **Tableau de bord candidat** : `/candidates/dashboard/`
- **Tableau de bord recruteur** : `/recruiters/dashboard/`
- **Administration Django** : `/admin/`

## 🧪 Commandes Utiles

```bash
# Créer les migrations
python manage.py makemigrations

# Appliquer les migrations
python manage.py migrate

# Créer un superutilisateur
python manage.py createsuperuser

# Collecter les fichiers statiques (pour la production)
python manage.py collectstatic

# Lancer les tests
python manage.py test
```

## 🌍 Configuration Régionale

L'application est configurée pour :
- **Langue** : Français (fr-fr)
- **Fuseau horaire** : Africa/Tunis

## 📸 Captures d'écran

Voir `core/img/image.png` pour une capture d'écran de l'interface principale de recherche d'offres.

## 🔧 Dépannage

### Problème : ModuleNotFoundError
**Solution** : Assurez-vous que l'environnement virtuel est activé et que Django est installé.

### Problème : Erreur de migration
**Solution** : Supprimez `db.sqlite3` et les fichiers dans les dossiers `migrations/` (sauf `__init__.py`), puis exécutez :
```bash
python manage.py makemigrations
python manage.py migrate
```

### Problème : Les emails ne sont pas envoyés
**Solution** : Vérifiez la configuration email dans `config/settings.py`. Pour les tests, utilisez Mailtrap.

## 📄 Licence

Ce projet est un projet éducatif/démonstration.

## 👤 Auteur

Développé dans le cadre d'un projet Django de recrutement intelligent.

## 🤝 Contribution

Les contributions sont les bienvenues ! N'hésitez pas à ouvrir une issue ou soumettre une pull request.

---

## 🔄 Première Installation (Nouveau Clone)

Si vous venez de cloner le projet, suivez ces étapes :

1. **Créer le fichier `.env`** avec vos credentials (voir `ENV_SETUP.md` ou copier depuis `.env.example` si disponible)

2. **Exécuter le script de configuration :**
   ```bash
   # Windows
   setup.bat
   
   # Linux/Mac
   bash setup.sh
   
   # Ou directement avec Python
   python setup.py
   ```

3. **Le script va :**
   - Créer une base de données fraîche (aucune donnée existante)
   - Appliquer toutes les migrations
   - Vous permettre de créer votre propre superutilisateur
   - Optionnellement charger des données de test

**⚠️ Important :** La base de données `db.sqlite3` n'est **PAS** incluse dans le repository. Chaque développeur doit créer sa propre base de données locale. Cela garantit que vous ne verrez pas les données d'autres développeurs.

**Note** : Ce projet est en mode développement. Pour la production, assurez-vous de :
- Changer `DEBUG = False` dans `settings.py`
- Configurer un vrai serveur email
- Utiliser une base de données de production (PostgreSQL, MySQL, etc.)
- Configurer `ALLOWED_HOSTS`
- Générer un nouveau `SECRET_KEY`

