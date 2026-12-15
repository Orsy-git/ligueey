# Plateforme LIGUËËY

Plateforme avec des espaces adaptés aux profils Entrepreneur, Demandeur d'emploi et Recruteur, ainsi qu'un back-office administrateur.

## Architecture

- **Frontend** : HTML, CSS, JavaScript natif, GSAP et ScrollTrigger.
- **Backend** : API REST Python avec FastAPI.
- **Base de test actuelle** : fichier SQLite `backend/ace.db`, utilisé par SQLAlchemy asynchrone et `aiosqlite`.

Le navigateur ne communique qu'avec l'API FastAPI. La clé de signature JWT et les paramètres SMTP restent côté serveur. Le fichier SQLite est local au backend et ignoré par Git.

## Démarrage local

Prérequis : Python 3.11 ou plus récent.

1. Dans PowerShell, depuis la racine du projet :

   ```powershell
   cd backend
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   Copy-Item .env.example .env
   ```

2. Dans `backend/.env`, remplacez `JWT_SECRET_KEY` par une clé aléatoire. Générez-en une avec :

   ```powershell
   python -c "import secrets; print(secrets.token_urlsafe(48))"
   ```

3. Créez les tables SQLite et le premier compte super-admin :

   ```powershell
   python -m app.init_db
   python -m app.create_admin
   ```

   La base est créée automatiquement dans `backend/ace.db`. Il n'est pas nécessaire d'installer ou de démarrer un serveur de base de données.

4. Démarrez l'application, toujours depuis `backend` :

   ```powershell
   python -m uvicorn app.main:app --reload --port 8002
   ```

5. Ouvrez `http://127.0.0.1:8002`. FastAPI sert les seuls fichiers publics nécessaires au frontend ; le reste du dossier (notamment `.env` et la base SQLite) n'est pas servi. La documentation interactive de l'API est disponible à `http://127.0.0.1:8002/docs`.

Pour exécuter les tests du backend, installez les dépendances de développement avec `pip install -r requirements-dev.txt`, puis lancez `python -m pytest tests`.

Le premier compte créé avec `python -m app.create_admin` est le **super-admin initial**. Il n'existe aucun mot de passe par défaut. À l'inscription, les utilisateurs choisissent un profil Entrepreneur, Demandeur d'emploi ou Recruteur. Les comptes existants sont conservés comme entrepreneurs lors de la mise à niveau de la base.

Les recruteurs doivent être approuvés par un administrateur avant de pouvoir consulter les candidats. Un candidat reste invisible aux recruteurs tant qu'il n'a pas choisi de publier son profil ; le CV est téléversé séparément et n'est accessible qu'au candidat, aux recruteurs approuvés pour un profil publié et aux administrateurs autorisés.

### Rôles administrateurs

Le super-admin a tous les droits et est le seul à pouvoir gérer les comptes admin :

- **Financement** : consulter/instruire les dossiers, noter, demander des compléments et exporter les dossiers validés.
- **Accompagnement** : traiter les demandes, échanger avec les porteurs et convertir une demande en dossier de financement.
- **Gestion des demandeurs** : consulter la liste des comptes porteurs.

Un compte admin métier peut cumuler plusieurs rôles. Dans **Comptes administrateurs**, le super-admin saisit le nom et l'e-mail ; l'application génère un mot de passe provisoire affiché une seule fois. Transmettez-le de manière sécurisée à son destinataire. À sa première connexion, l'admin doit choisir son propre mot de passe avant d'utiliser la plateforme. Le super-admin peut ensuite modifier les rôles ou suspendre le compte.

Pour repartir avec une base vide en développement, arrêtez l'application, supprimez uniquement `backend/ace.db`, puis relancez `python -m app.init_db` et `python -m app.create_admin`. Cette opération supprime tous les comptes et dossiers stockés dans cette base.

## Fonctions V1

- Inscription, connexion et sessions avec jetons JWT, et formulaires adaptés
  aux profils Entrepreneur, Demandeur d'emploi et Recruteur.
- Profils candidats avec domaine recherché, métier, compétences, expérience,
  disponibilité et CV privé ; publication du profil soumise au choix explicite
  du candidat.
- Recherche de candidats publiée réservée aux recruteurs approuvés et
  validation/révocation des recruteurs par les administrateurs autorisés.
- Informations de profil adaptées au compte : les informations entrepreneur
  (sexe, année de naissance et situation professionnelle) ne sont demandées
  qu'à ce profil ; téléphone, ville et quartier restent communs.
- Dashboard super-admin avec des statistiques agrégées sur les inscriptions,
  le sexe, les tranches d'âge, les régions, les villes, les quartiers et les
  situations professionnelles, l'évolution des inscriptions et l'export Excel
  protégé de ces indicateurs agrégés.
- Espace Entrepreneur pour les demandes de financement, l'accompagnement et
  les informations d'entreprise.
- Espace Demandeur d'emploi pour gérer son profil et sa visibilité.
- Espace Recruteur en attente de validation, puis recherche et consultation
  des profils candidats publiés.
- Choix d'un secteur d'activité dans les demandes de financement et
  d'accompagnement, avec saisie libre pour « Autre » ; les secteurs connus
  couvrent notamment l'agriculture, le commerce, l'artisanat, le numérique et
  les services.
- Pièces justificatives du financement séparées par catégorie : CNI, business
  plan, RCCM, NINEA, statuts et documents financiers requis au dépôt ; devis
  et autres documents facultatifs. Leur catégorie reste visible dans le dossier
  et les archives.
- Si des pièces requises manquent, le dossier reste en brouillon et propose un
  accompagnement prérempli, lié au dossier de financement pour suivre les
  pièces à réunir. Une case « Je n'ai pas encore les documents requis » permet
  aussi de demander directement cet accompagnement. Le dépôt est contrôlé côté
  API.
- Création et sauvegarde automatique de brouillons, soumission et suivi des dossiers de financement.
- Téléversement et téléchargement authentifiés des pièces justificatives dans un répertoire privé.
- Demandes d'accompagnement, échanges de messages et suivi des statuts.
- Formulaires d'accompagnement adaptés au type choisi : création d'entreprise,
  stratégie, combinaison des deux ou recherche d'emploi (secteurs souhaités,
  métier, expérience, disponibilité d'un CV et besoins d'aide).
- Back-office administrateur : instruction, notation interne, avis et demandes de compléments.
- Gestion des rôles administrateurs par le super-admin, avec permissions vérifiées aussi côté API.
- Export PDF/ZIP des dossiers validés.
- Journalisation des changements de statut.
- Notifications SMTP facultatives, activées lorsque les paramètres SMTP sont fournis.

Les statistiques du dashboard sont agrégées et réservées au super-admin ; elles
n'exposent ni les noms ni les adresses personnelles. Les anciennes adresses
libres ne sont pas converties automatiquement en quartiers : les comptes
historiques apparaissent comme « non renseignés » jusqu'à la mise à jour de leur profil.

Les fichiers téléversés sont limités à 10 Mo et aux PDF/JPEG/PNG/WEBP. La validation du type et de la signature des formats courants est effectuée côté serveur. SQLite sert ici au développement et aux tests ; avant une mise en production, prévoyez une migration contrôlée vers une base serveur adaptée, des sauvegardes, une rotation des secrets, HTTPS, une politique de conservation et les mesures nécessaires à la conformité CDP. Conservez au moins un super-admin de confiance actif ; cette version ne permet pas aux super-admins de modifier ou suspendre d'autres super-admins depuis le portail.

## Configuration

`backend/.env.example` liste les paramètres serveur. La base de développement est configurée dans `backend/app/database.py` et stockée dans `backend/ace.db` ; aucune URL ni aucun identifiant de base ne sont nécessaires.

`config.js` contient uniquement le chemin public de l'API. N'y placez jamais de secret JWT ou de clé serveur.
