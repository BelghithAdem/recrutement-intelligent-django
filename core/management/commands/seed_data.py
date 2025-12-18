"""
Script de génération de données de test pour toutes les applications
Usage: python manage.py seed_data
"""
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta, date
from decimal import Decimal
import random

from candidates.models import Competence, Candidat, Candidature
from recruiters.models import Offre


class Command(BaseCommand):
    help = 'Génère des données de test pour toutes les applications'

    def add_arguments(self, parser):
        parser.add_argument(
            '--clear',
            action='store_true',
            help='Supprime toutes les données existantes avant de créer de nouvelles données',
        )

    def handle(self, *args, **options):
        if options['clear']:
            self.stdout.write(self.style.WARNING('Suppression des données existantes...'))
            Candidature.objects.all().delete()
            Candidat.objects.all().delete()
            Offre.objects.all().delete()
            Competence.objects.all().delete()
            # Ne pas supprimer les utilisateurs admin
            User.objects.filter(is_superuser=False).delete()
            self.stdout.write(self.style.SUCCESS('Données supprimées.'))

        self.stdout.write(self.style.SUCCESS('Début de la génération des données...'))

        # 1. Créer les compétences
        self.create_competences()

        # 2. Créer les utilisateurs (candidats et recruteurs)
        candidats_users, recruteurs_users = self.create_users()

        # 3. Créer les profils candidats
        candidats = self.create_candidats(candidats_users)

        # 4. Créer les offres d'emploi
        offres = self.create_offres(recruteurs_users)

        # 5. Créer les candidatures
        self.create_candidatures(candidats, offres)

        self.stdout.write(self.style.SUCCESS('\n[SUCCESS] Generation des donnees terminee avec succes!'))
        self.stdout.write(self.style.SUCCESS(f'[RESUME] Resume:'))
        self.stdout.write(self.style.SUCCESS(f'   - Compétences: {Competence.objects.count()}'))
        self.stdout.write(self.style.SUCCESS(f'   - Utilisateurs: {User.objects.count()}'))
        self.stdout.write(self.style.SUCCESS(f'   - Candidats: {Candidat.objects.count()}'))
        self.stdout.write(self.style.SUCCESS(f'   - Offres: {Offre.objects.count()}'))
        self.stdout.write(self.style.SUCCESS(f'   - Candidatures: {Candidature.objects.count()}'))

    def create_competences(self):
        """Crée les compétences"""
        self.stdout.write('Création des compétences...')
        
        competences_data = [
            # Compétences techniques
            ('Python', 'technique'),
            ('Django', 'technique'),
            ('JavaScript', 'technique'),
            ('React', 'technique'),
            ('Vue.js', 'technique'),
            ('Node.js', 'technique'),
            ('Java', 'technique'),
            ('Spring Boot', 'technique'),
            ('PHP', 'technique'),
            ('Laravel', 'technique'),
            ('SQL', 'technique'),
            ('PostgreSQL', 'technique'),
            ('MongoDB', 'technique'),
            ('Docker', 'technique'),
            ('Kubernetes', 'technique'),
            ('Git', 'technique'),
            ('Linux', 'technique'),
            ('AWS', 'technique'),
            ('Azure', 'technique'),
            ('HTML/CSS', 'technique'),
            ('TypeScript', 'technique'),
            ('Angular', 'technique'),
            
            # Soft skills
            ('Communication', 'soft_skill'),
            ('Travail d\'équipe', 'soft_skill'),
            ('Leadership', 'soft_skill'),
            ('Gestion de projet', 'soft_skill'),
            ('Résolution de problèmes', 'soft_skill'),
            ('Créativité', 'soft_skill'),
            ('Adaptabilité', 'soft_skill'),
            ('Organisation', 'soft_skill'),
            ('Gestion du temps', 'soft_skill'),
            ('Esprit d\'analyse', 'soft_skill'),
            
            # Langues
            ('Français', 'langue'),
            ('Anglais', 'langue'),
            ('Arabe', 'langue'),
            ('Espagnol', 'langue'),
            ('Allemand', 'langue'),
            ('Italien', 'langue'),
        ]

        created = 0
        for nom, categorie in competences_data:
            competence, created_flag = Competence.objects.get_or_create(
                nom=nom,
                defaults={'categorie': categorie}
            )
            if created_flag:
                created += 1

        self.stdout.write(self.style.SUCCESS(f'   - {created} competences creees'))

    def create_users(self):
        """Crée les utilisateurs (candidats et recruteurs)"""
        self.stdout.write('Création des utilisateurs...')

        # Candidats
        candidats_data = [
            ('ahmed.benali', 'Ahmed', 'Benali', 'ahmed.benali@email.com', 'candidat123'),
            ('sarah.tunis', 'Sarah', 'Tunis', 'sarah.tunis@email.com', 'candidat123'),
            ('mohamed.chaabane', 'Mohamed', 'Chaabane', 'mohamed.chaabane@email.com', 'candidat123'),
            ('fatma.khelifi', 'Fatma', 'Khelifi', 'fatma.khelifi@email.com', 'candidat123'),
            ('youssef.hamdi', 'Youssef', 'Hamdi', 'youssef.hamdi@email.com', 'candidat123'),
            ('amira.slim', 'Amira', 'Slim', 'amira.slim@email.com', 'candidat123'),
            ('karim.bouazizi', 'Karim', 'Bouazizi', 'karim.bouazizi@email.com', 'candidat123'),
            ('leila.mansouri', 'Leila', 'Mansouri', 'leila.mansouri@email.com', 'candidat123'),
        ]

        # Recruteurs
        recruteurs_data = [
            ('recruteur1', 'Jean', 'Dupont', 'jean.dupont@techcorp.com', 'recruteur123'),
            ('recruteur2', 'Marie', 'Martin', 'marie.martin@innovate.com', 'recruteur123'),
            ('recruteur3', 'Pierre', 'Bernard', 'pierre.bernard@startup.com', 'recruteur123'),
            ('recruteur4', 'Sophie', 'Dubois', 'sophie.dubois@digital.com', 'recruteur123'),
        ]

        candidats_users = []
        for username, first_name, last_name, email, password in candidats_data:
            user, created = User.objects.get_or_create(
                username=username,
                defaults={
                    'first_name': first_name,
                    'last_name': last_name,
                    'email': email,
                    'is_active': True,
                }
            )
            if created:
                user.set_password(password)
                user.save()
            candidats_users.append(user)

        recruteurs_users = []
        for username, first_name, last_name, email, password in recruteurs_data:
            user, created = User.objects.get_or_create(
                username=username,
                defaults={
                    'first_name': first_name,
                    'last_name': last_name,
                    'email': email,
                    'is_active': True,
                }
            )
            if created:
                user.set_password(password)
                user.save()
            recruteurs_users.append(user)

        self.stdout.write(self.style.SUCCESS(f'   - {len(candidats_users)} candidats crees'))
        self.stdout.write(self.style.SUCCESS(f'   - {len(recruteurs_users)} recruteurs crees'))
        
        return candidats_users, recruteurs_users

    def create_candidats(self, users):
        """Crée les profils candidats"""
        self.stdout.write('Création des profils candidats...')

        villes = ['Tunis', 'Sfax', 'Sousse', 'Ariana', 'Bizerte', 'Gabès', 'Kairouan', 'Gafsa']
        niveaux_etude = ['bac', 'bac+2', 'bac+3', 'bac+5', 'doctorat']
        types_contrat = ['cdi', 'cdd', 'stage', 'freelance']
        competences = list(Competence.objects.all())

        candidats = []
        for i, user in enumerate(users):
            candidat, created = Candidat.objects.get_or_create(
                user=user,
                defaults={
                    'telephone': f'+216 {random.randint(20000000, 99999999)}',
                    'ville': random.choice(villes),
                    'annees_experience': random.randint(0, 10),
                    'niveau_etude': random.choice(niveaux_etude),
                    'salaire_min': Decimal(random.randint(800, 3000)),
                    'types_contrat': random.choice(types_contrat),
                    'disponibilite': date.today() + timedelta(days=random.randint(0, 90)),
                    'bio': f'Candidat passionné avec {random.randint(1, 10)} ans d\'expérience dans le domaine. '
                           f'Motivé et prêt à relever de nouveaux défis.',
                }
            )
            if created:
                # Ajouter des compétences aléatoires
                num_competences = random.randint(3, 8)
                candidat.competences.set(random.sample(competences, min(num_competences, len(competences))))
            candidats.append(candidat)

        self.stdout.write(self.style.SUCCESS(f'   - {len(candidats)} profils candidats crees'))
        return candidats

    def create_offres(self, recruteurs_users):
        """Crée les offres d'emploi"""
        self.stdout.write('Création des offres d\'emploi...')

        offres_data = [
            {
                'titre': 'Développeur Full Stack Python/Django',
                'entreprise': 'TechCorp Solutions',
                'ville': 'Tunis',
                'description': 'Nous recherchons un développeur full stack expérimenté pour rejoindre notre équipe dynamique.',
                'missions': 'Développement d\'applications web, maintenance du code existant, collaboration avec l\'équipe.',
                'profil_recherche': 'Profil avec au moins 3 ans d\'expérience en Python/Django, connaissance de React.',
                'type_contrat': 'cdi',
                'annees_experience_min': 3,
                'annees_experience_max': 7,
                'niveau_etude_min': 'bac+3',
                'salaire_min': Decimal('2000'),
                'salaire_max': Decimal('3500'),
                'competences': ['Python', 'Django', 'React', 'JavaScript', 'SQL'],
            },
            {
                'titre': 'Développeur Frontend React',
                'entreprise': 'Innovate Digital',
                'ville': 'Sfax',
                'description': 'Poste de développeur frontend pour travailler sur des projets innovants.',
                'missions': 'Développement d\'interfaces utilisateur, optimisation des performances, tests.',
                'profil_recherche': 'Maîtrise de React, TypeScript, et des outils modernes de développement.',
                'type_contrat': 'cdi',
                'annees_experience_min': 2,
                'annees_experience_max': 5,
                'niveau_etude_min': 'bac+3',
                'salaire_min': Decimal('1800'),
                'salaire_max': Decimal('3000'),
                'competences': ['React', 'JavaScript', 'TypeScript', 'HTML/CSS'],
            },
            {
                'titre': 'Développeur Backend Java',
                'entreprise': 'StartupTech',
                'ville': 'Tunis',
                'description': 'Rejoignez notre équipe backend pour développer des APIs robustes.',
                'missions': 'Développement d\'APIs REST, optimisation des bases de données, architecture microservices.',
                'profil_recherche': 'Expérience en Java, Spring Boot, et bases de données relationnelles.',
                'type_contrat': 'cdi',
                'annees_experience_min': 4,
                'annees_experience_max': 8,
                'niveau_etude_min': 'bac+5',
                'salaire_min': Decimal('2500'),
                'salaire_max': Decimal('4000'),
                'competences': ['Java', 'Spring Boot', 'SQL', 'PostgreSQL'],
            },
            {
                'titre': 'Stagiaire Développement Web',
                'entreprise': 'Digital Agency',
                'ville': 'Sousse',
                'description': 'Stage de 6 mois pour un étudiant en développement web.',
                'missions': 'Assistance au développement, apprentissage des technologies modernes.',
                'profil_recherche': 'Étudiant en informatique, motivation et envie d\'apprendre.',
                'type_contrat': 'stage',
                'annees_experience_min': 0,
                'annees_experience_max': 1,
                'niveau_etude_min': 'bac+3',
                'salaire_min': Decimal('500'),
                'salaire_max': Decimal('800'),
                'competences': ['HTML/CSS', 'JavaScript', 'Git'],
            },
            {
                'titre': 'DevOps Engineer',
                'entreprise': 'Cloud Solutions',
                'ville': 'Ariana',
                'description': 'Ingénieur DevOps pour gérer notre infrastructure cloud.',
                'missions': 'Gestion de l\'infrastructure, CI/CD, monitoring, sécurité.',
                'profil_recherche': 'Expérience avec Docker, Kubernetes, AWS ou Azure.',
                'type_contrat': 'cdi',
                'annees_experience_min': 3,
                'annees_experience_max': None,
                'niveau_etude_min': 'bac+5',
                'salaire_min': Decimal('3000'),
                'salaire_max': Decimal('5000'),
                'competences': ['Docker', 'Kubernetes', 'AWS', 'Linux', 'Git'],
            },
            {
                'titre': 'Développeur PHP Laravel',
                'entreprise': 'Web Agency',
                'ville': 'Tunis',
                'description': 'Développeur PHP expérimenté pour projets web complexes.',
                'missions': 'Développement d\'applications web, intégration de systèmes, maintenance.',
                'profil_recherche': 'Maîtrise de PHP, Laravel, et bases de données.',
                'type_contrat': 'cdi',
                'annees_experience_min': 2,
                'annees_experience_max': 6,
                'niveau_etude_min': 'bac+3',
                'salaire_min': Decimal('1500'),
                'salaire_max': Decimal('2800'),
                'competences': ['PHP', 'Laravel', 'SQL', 'JavaScript'],
            },
            {
                'titre': 'Développeur Full Stack JavaScript',
                'entreprise': 'TechStart',
                'ville': 'Sfax',
                'description': 'Poste full stack pour développer des applications modernes.',
                'missions': 'Développement frontend et backend, architecture d\'applications.',
                'profil_recherche': 'Node.js, React, bases de données NoSQL.',
                'type_contrat': 'cdi',
                'annees_experience_min': 3,
                'annees_experience_max': 7,
                'niveau_etude_min': 'bac+3',
                'salaire_min': Decimal('2200'),
                'salaire_max': Decimal('3800'),
                'competences': ['Node.js', 'React', 'JavaScript', 'MongoDB'],
            },
            {
                'titre': 'Chef de Projet IT',
                'entreprise': 'Management Solutions',
                'ville': 'Tunis',
                'description': 'Poste de chef de projet pour gérer des projets IT.',
                'missions': 'Gestion de projet, coordination d\'équipes, suivi des livrables.',
                'profil_recherche': 'Expérience en gestion de projet, compétences techniques solides.',
                'type_contrat': 'cdi',
                'annees_experience_min': 5,
                'annees_experience_max': None,
                'niveau_etude_min': 'bac+5',
                'salaire_min': Decimal('3500'),
                'salaire_max': Decimal('5500'),
                'competences': ['Gestion de projet', 'Communication', 'Leadership', 'Organisation'],
            },
        ]

        offres = []
        competences_all = {c.nom: c for c in Competence.objects.all()}
        
        for i, offre_data in enumerate(offres_data):
            recruteur = recruteurs_users[i % len(recruteurs_users)]
            
            offre, created = Offre.objects.get_or_create(
                titre=offre_data['titre'],
                recruteur=recruteur,
                defaults={
                    'entreprise': offre_data['entreprise'],
                    'ville': offre_data['ville'],
                    'description': offre_data['description'],
                    'missions': offre_data['missions'],
                    'profil_recherche': offre_data['profil_recherche'],
                    'type_contrat': offre_data['type_contrat'],
                    'annees_experience_min': offre_data['annees_experience_min'],
                    'annees_experience_max': offre_data.get('annees_experience_max'),
                    'niveau_etude_min': offre_data['niveau_etude_min'],
                    'salaire_min': offre_data['salaire_min'],
                    'salaire_max': offre_data.get('salaire_max'),
                    'active': True,
                    'date_limite': date.today() + timedelta(days=random.randint(30, 90)),
                }
            )
            
            if created:
                # Ajouter les compétences requises
                competences_requises = [
                    competences_all[nom] for nom in offre_data['competences']
                    if nom in competences_all
                ]
                offre.competences_requises.set(competences_requises)
            
            offres.append(offre)

        self.stdout.write(self.style.SUCCESS(f'   - {len(offres)} offres creees'))
        return offres

    def create_candidatures(self, candidats, offres):
        """Crée les candidatures"""
        self.stdout.write('Création des candidatures...')

        statuts = ['en_attente', 'vue', 'retenue', 'entretien', 'acceptee', 'refusee']
        lettres_motivation = [
            'Je suis très intéressé par ce poste et je pense avoir les compétences nécessaires.',
            'Mon expérience correspond parfaitement à vos attentes.',
            'Je serais ravi de rejoindre votre équipe et contribuer à vos projets.',
            'Ce poste représente une excellente opportunité pour ma carrière.',
        ]

        candidatures_created = 0
        for candidat in candidats:
            # Chaque candidat postule à 2-4 offres aléatoires
            num_applications = random.randint(2, min(4, len(offres)))
            offres_choisies = random.sample(offres, num_applications)
            
            for offre in offres_choisies:
                # Calculer un score de match basique
                competences_candidat = set(candidat.competences.all())
                competences_offre = set(offre.competences_requises.all())
                competences_communes = competences_candidat & competences_offre
                
                if competences_offre:
                    score_base = int((len(competences_communes) / len(competences_offre)) * 100)
                else:
                    score_base = 50
                
                # Ajuster selon l'expérience
                if candidat.annees_experience >= offre.annees_experience_min:
                    score_base = min(100, score_base + 10)
                else:
                    score_base = max(0, score_base - 20)
                
                # Ajuster selon le niveau d'étude
                niveaux = ['bac', 'bac+2', 'bac+3', 'bac+5', 'doctorat']
                if niveaux.index(candidat.niveau_etude) >= niveaux.index(offre.niveau_etude_min):
                    score_base = min(100, score_base + 5)
                
                score_match = max(0, min(100, score_base + random.randint(-10, 10)))
                
                # Déterminer le statut selon le score
                if score_match >= 80:
                    statut = random.choice(['retenue', 'entretien', 'acceptee'])
                elif score_match >= 60:
                    statut = random.choice(['vue', 'retenue'])
                else:
                    statut = random.choice(['en_attente', 'vue', 'refusee'])
                
                candidature, created = Candidature.objects.get_or_create(
                    candidat=candidat,
                    offre=offre,
                    defaults={
                        'score_match': score_match,
                        'statut': statut,
                        'lettre_motivation': random.choice(lettres_motivation),
                        'notes_recruteur': 'Candidat intéressant' if score_match >= 70 else '',
                    }
                )
                if created:
                    candidatures_created += 1

        self.stdout.write(self.style.SUCCESS(f'   - {candidatures_created} candidatures creees'))

