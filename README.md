# HotelConnect AI

Plateforme de démonstration de réservation hôtelière ciblant Cotonou, Abomey-Calavi et Porto-Novo (Bénin).

## Stack
- Frontend : React + TypeScript + Vite
- Backend : Python + Django + Django REST Framework
- Base locale : SQLite ; production : PostgreSQL Neon
- Carte : Leaflet + OpenStreetMap
- Paiement : règlement sur place uniquement, aucun paiement en ligne

## Démarrage local
Backend : `cd backend && python -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt && python manage.py migrate && python manage.py seed_demo && python manage.py runserver`
Frontend : `cd frontend && npm install && npm run dev`

## Déploiement
Le fichier `render.yaml` décrit l'API Django et le frontend React. Configurez les variables secrètes dans Render, jamais dans GitHub :
- API : `DATABASE_URL` (connexion Neon), `SECRET_KEY`, `DEBUG=0`, `ALLOWED_HOSTS=.onrender.com`, `CORS_ALLOWED_ORIGINS=https://URL-FRONTEND.onrender.com`
- Frontend : `VITE_API_URL=https://URL-API.onrender.com/api`

Le build de l'API génère les migrations, les applique et charge les données de démonstration.

## Comptes de démonstration
- Client : `demo_client` / `ClientDemo2026!`
- Hôtelier : `demo_owner` / `OwnerDemo2026!`
- Admin : `admin` / `HotelConnectDemo2026!`

**Important :** cette version est un prototype de démonstration. Changez les mots de passe avant toute utilisation réelle. Les paiements électroniques et l'assistant IA distant ne sont pas implémentés.
