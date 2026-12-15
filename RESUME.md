# Résumé du projet LIGUËËY

LIGUËËY est un portail web destiné aux entrepreneurs et porteurs de projet au Sénégal. Il centralise les demandes de financement et d’accompagnement, ainsi que leur suivi par les équipes administratives.

## Ce que l’application permet

- Créer un compte et gérer son profil et les informations de son entreprise.
- Préparer, enregistrer et soumettre une demande de financement avec ses pièces justificatives.
- Demander un accompagnement pour créer ou développer une activité, ou pour rechercher un emploi.
- Échanger des messages et suivre l’avancement des demandes.
- Pour les administrateurs, instruire les dossiers, demander des compléments, gérer les rôles et exporter certains dossiers ou indicateurs.

## Technologies

L’interface est réalisée en HTML, CSS et JavaScript natif. Le serveur est une API Python avec FastAPI ; il gère l’authentification, les permissions, les dossiers et les fichiers téléversés. Les données sont stockées dans SQLite avec SQLAlchemy asynchrone.

## Organisation

- `index.html`, `styles.css`, `src/` : interface et appels à l’API.
- `backend/app/` : API, modèles de données, sécurité et configuration.
- `backend/tests/` : tests du backend.

## Démarrage

Pour les prérequis, la configuration, les commandes de démarrage et les tests, consulter le [README.md](./README.md). En bref, l’application se lance depuis `backend` avec `python -m uvicorn app.main:app --reload --port 8002`, puis s’ouvre sur `http://127.0.0.1:8002`.
