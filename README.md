# HotelConnect AI

**HotelConnect AI** est une plateforme web de découverte et de réservation d’hébergements. Elle permet aux voyageurs de rechercher des hôtels, consulter leurs fiches, visualiser leur emplacement, préparer une réservation et retrouver les informations liées à leur compte. Le projet comprend également une interface d’administration et une assistante conversationnelle.

Le projet a été conçu et développé par les membres du **Groupe 3**, dirigé par **Boniface Dekal**, dans le cadre d’un challenge de développement web.

> **État du produit :** le dépôt contient un prototype fonctionnel en cours de consolidation. La présence d’une fonctionnalité dans le code ne signifie pas qu’elle est configurée, alimentée en données ou opérationnelle en production. Les limites connues sont précisées dans ce document et dans [TASKS.md](TASKS.md).

---

## Sommaire

- [Objectif et périmètre](#objectif-et-périmètre)
- [Les espaces et fonctionnalités](#les-espaces-et-fonctionnalités)
- [Architecture générale](#architecture-générale)
- [Technologies utilisées](#technologies-utilisées)
- [Structure du dépôt](#structure-du-dépôt)
- [Backend et API](#backend-et-api)
- [Modèle de données](#modèle-de-données)
- [Assistante IA](#assistante-ia)
- [Carte et données géographiques](#carte-et-données-géographiques)
- [Langues et thèmes](#langues-et-thèmes)
- [Installation locale](#installation-locale)
- [Configuration](#configuration)
- [Déploiement](#déploiement)
- [Données de démonstration et hôtels africains](#données-de-démonstration-et-hôtels-africains)
- [Vérifications](#vérifications)
- [Sécurité et précautions](#sécurité-et-précautions)
- [Limites et prochaines étapes](#limites-et-prochaines-étapes)
- [Documentation complémentaire](#documentation-complémentaire)

---

## Objectif et périmètre

HotelConnect AI vise à simplifier la découverte d’hébergements et le parcours de réservation, avec une attention particulière portée aux destinations africaines.

La plateforme regroupe trois grands espaces :

1. **Espace public :** découverte, recherche, consultation des hôtels et carte.
2. **Espace client :** compte personnel, réservations, favoris, notifications et profil.
3. **Espace administration :** suivi de l’activité et gestion des hôtels, réservations, utilisateurs et chambres.

Une assistante conversationnelle aide les visiteurs à comprendre le fonctionnement du site et à naviguer dans ses différentes sections.

---

## Les espaces et fonctionnalités

### 1. Site public et découverte des hôtels

- Page d’accueil et présentation de la plateforme.
- Recherche d’hébergements par destination, mots-clés et dates.
- Catalogue des hôtels approuvés.
- Recherche dans les noms, descriptions et adresses.
- Filtrage par ville.
- Fiches détaillées des établissements avec les informations disponibles.
- Carte interactive des hôtels géolocalisés.
- Présentation du parcours de recherche et de réservation.
- Accès à l’assistante virtuelle.

Les informations visibles dépendent des données enregistrées pour chaque établissement. Une fiche présente dans le catalogue ne garantit pas qu’une chambre ou une disponibilité soit configurée.

### 2. Espace client

- Création de compte avec adresse e-mail et mot de passe.
- Connexion et vérification de l’authentification.
- Mise à jour du profil.
- Consultation des réservations et séjours.
- Consultation des détails d’une réservation.
- Annulation d’une réservation lorsque les règles métier le permettent.
- Gestion des hôtels favoris.
- Consultation des notifications.
- Accès à l’assistante conversationnelle.

### 3. Parcours de réservation

Le parcours prévoit :

1. La sélection d’un hôtel.
2. Le choix des dates d’arrivée et de départ.
3. Le nombre de voyageurs.
4. La consultation des types de chambres et des disponibilités configurées.
5. La vérification des informations et du montant.
6. La création de la réservation.

Le backend doit rester la source de vérité pour les dates, les tarifs, les disponibilités, les droits et les montants.

**Paiement :** le règlement est prévu sur place auprès de l’établissement. Aucun paiement en ligne par carte ou portefeuille électronique n’est actuellement intégré.

### 4. Espace hôtelier et gestion des établissements

Le modèle de données prévoit un propriétaire associé à un hôtel, des types de chambres, des unités physiques et des disponibilités par date. L’administration permet actuellement de gérer les fiches d’hôtels et les chambres.

Un portail hôtelier autonome complet ne doit pas être considéré comme livré tant que ses parcours et permissions ne sont pas finalisés et vérifiés.

### 5. Administration

L’interface d’administration est accessible par la route :

`/administration`

Elle comprend notamment :

- Vue générale et indicateurs d’activité.
- Liste et gestion des hôtels.
- Validation, mise en attente ou suspension d’un hôtel.
- Gestion des réservations et de leurs statuts.
- Consultation et gestion des utilisateurs.
- Gestion des types de chambres et des unités physiques.
- Suivi des paiements enregistrés sur place et des montants reçus.

L’accès aux API d’administration est protégé par les permissions d’administrateur. Il ne faut pas contourner ces permissions.

---

## Architecture générale

Le projet est organisé en deux applications principales : un frontend React et une API backend Django.

```text
Utilisateur / Navigateur
        |
        v
Frontend React + TypeScript + Vite
        |
        |---- Site public et recherche
        |---- Espace client
        |---- Administration (/administration)
        |---- Carte Leaflet / OpenStreetMap
        |---- Interface de l'assistante
        |
        | Requêtes HTTP / JSON
        v
API Django REST Framework
        |
        |---- Authentification et comptes
        |---- Hôtels et chambres
        |---- Inventaire et disponibilités
        |---- Réservations et paiements
        |---- Favoris, avis et notifications
        |---- Administration
        |---- Assistante IA et mémoire
        |
        v
Base de données
   SQLite en local
   PostgreSQL en production (Neon prévu via DATABASE_URL)

Services externes :
   OpenRouter pour les réponses de l'assistante IA
   OpenStreetMap pour les fonds de carte
   Render pour l'hébergement du frontend et de l'API
```

### Communication frontend / backend

- Le frontend appelle les routes de l’API sous `/api/`.
- Les données sont échangées au format JSON.
- `VITE_API_URL` définit l’adresse de l’API côté frontend.
- En développement, Vite peut relayer les requêtes grâce à `VITE_API_PROXY_TARGET`.
- Django expose les routes de l’application depuis `backend/config/urls.py` et `backend/booking/urls.py`.

Le frontend ne doit pas décider seul d’une disponibilité, d’un tarif final ou d’un droit d’accès : ces validations appartiennent au backend.

---

## Technologies utilisées

| Couche | Technologie | Rôle |
|---|---|---|
| Interface | React | Construction des interfaces |
| Langage frontend | TypeScript | Typage et structuration du code |
| Outil frontend | Vite | Développement et compilation |
| Styles | CSS | Mise en page, responsive et thèmes |
| Icônes | Lucide React | Icônes de l’interface |
| Internationalisation | i18next, react-i18next | Français et anglais |
| Cartographie | Leaflet, React Leaflet | Carte interactive |
| Fonds de carte | OpenStreetMap | Affichage cartographique |
| Backend | Python, Django | Logique serveur |
| API | Django REST Framework | Endpoints JSON |
| CORS | django-cors-headers | Accès contrôlé entre frontend et API |
| Base locale | SQLite | Développement local |
| Base de production | PostgreSQL | Stockage relationnel de production |
| Connexion DB | dj-database-url, psycopg | Configuration et pilote PostgreSQL |
| Serveur HTTP | Gunicorn | Exécution Django en production |
| Fichiers statiques | WhiteNoise | Distribution des fichiers statiques Django |
| Assistante IA | OpenRouter | Accès au service de génération de réponses |
| Hébergement | Render | Hébergement du frontend et du backend |

Les versions et dépendances exactes sont déclarées dans `frontend/package.json` et `backend/requirements.txt`.

---

## Structure du dépôt

```text
Hotel_ia/
├── README.md
├── PROJECT_CONTEXT.md
├── ARCHITECTURE.md
├── TASKS.md
├── CHANGELOG.md
├── AGENTS.md
├── render.yaml
│
├── backend/
│   ├── manage.py
│   ├── requirements.txt
│   ├── .env.example
│   ├── AFRICAN_HOTELS.md
│   ├── config/
│   │   ├── settings.py
│   │   ├── urls.py
│   │   ├── wsgi.py
│   │   └── ...
│   ├── booking/
│   │   ├── models.py
│   │   ├── views.py
│   │   ├── admin_api.py
│   │   ├── serializers.py
│   │   ├── urls.py
│   │   ├── assistant.py
│   │   ├── migrations/
│   │   └── management/commands/
│   └── templates/
│
└── frontend/
    ├── package.json
    ├── index.html
    ├── vite.config.ts
    └── src/
        ├── main.tsx
        ├── App.tsx
        ├── AdminApp.tsx
        ├── style.css
        ├── admin.css
        ├── components/
        ├── i18n/
        │   └── locales/
        │       ├── fr/
        │       └── en/
        └── types/
```

### Rôle des dossiers importants

- `backend/config/` : paramètres Django, routes principales et configuration WSGI.
- `backend/booking/` : application métier, modèles, API, sérialisation, logique de réservation et administration.
- `backend/booking/migrations/` : historique des évolutions du schéma de base de données.
- `backend/booking/management/commands/` : commandes de chargement des données.
- `frontend/src/App.tsx` : interface publique et parcours client.
- `frontend/src/AdminApp.tsx` : interface d’administration.
- `frontend/src/components/` : composants réutilisables.
- `frontend/src/i18n/` : configuration et traductions de l’interface.
- `render.yaml` : description des services Render.

---

## Backend et API

Le backend est une application Django exposant une API REST avec Django REST Framework.

### Principales routes

| Route | Fonction |
|---|---|
| `POST /api/auth/register/` | Création d’un compte |
| `POST /api/auth/check/` | Vérification de la session / authentification |
| `PATCH /api/profile/` | Mise à jour du profil |
| `GET /api/hotels/` | Catalogue des hôtels |
| `GET /api/hotels/{slug}/` | Détail d’un hôtel |
| `GET /api/hotels/{id}/reviews/` | Avis d’un hôtel |
| `GET /api/bookings/` | Réservations du client |
| `GET /api/rooms/availability/` | Disponibilités des chambres |
| `POST /api/bookings/create/` | Création d’une réservation |
| `POST /api/bookings/{id}/cancel/` | Annulation d’une réservation |
| `GET /api/favorites/` | Favoris |
| `GET /api/notifications/` | Notifications |
| `GET /api/dashboard/` | Données du tableau de bord client |
| `POST /api/assistant/` | Conversation avec l’assistante |
| `GET /api/assistant/memory/` | État de la mémoire de l’assistante |
| `DELETE /api/assistant/memory/` | Suppression de la mémoire personnelle |
| `GET /api/admin/overview/` | Indicateurs d’administration |
| `GET /api/admin/hotels/` | Gestion des hôtels |
| `GET /api/admin/bookings/` | Gestion des réservations |
| `GET /api/admin/users/` | Gestion des utilisateurs |
| `GET /api/admin/rooms/` | Gestion des chambres |

Les méthodes HTTP acceptées et les formats de requête/réponse sont définis dans les vues et sérialiseurs du backend. Le tableau présente les routes principales, pas une spécification exhaustive de chaque méthode.

### Authentification et permissions

Le backend utilise le système de comptes Django. Les endpoints protégés vérifient l’identité de l’utilisateur. Les endpoints d’administration utilisent une authentification dédiée au projet et la permission `IsAdminUser`.

Les mots de passe doivent être stockés uniquement sous forme de hash géré par Django. Les secrets ne doivent jamais être intégrés au code source.

---

## Modèle de données

Les principaux modèles présents dans `backend/booking/models.py` sont :

| Modèle | Rôle |
|---|---|
| `Hotel` | Établissement, adresse, statut, propriétaire et coordonnées |
| `RoomType` | Catégorie de chambre, capacité, tarif et nombre d’unités |
| `HotelRoom` | Unité physique / numéro de chambre |
| `Inventory` | Quantité disponible par type de chambre et par date |
| `Booking` | Réservation, client, hôtel, dates, statut et montant |
| `BookingLine` | Détail des chambres réservées et tarifs |
| `PaymentRecord` | Paiement reçu et enregistré |
| `Favorite` | Hôtel enregistré par un utilisateur |
| `Review` | Note et commentaire d’un client |
| `Message` | Message entre utilisateurs |
| `Notification` | Notification personnelle |
| `AssistantMemory` | Résumé et historique récent de l’assistante par utilisateur |

### Relations principales

- Un hôtel peut posséder plusieurs types de chambres.
- Un type de chambre peut être associé à plusieurs unités physiques.
- L’inventaire suit les disponibilités par date et par type de chambre.
- Une réservation appartient à un client et à un hôtel.
- Une réservation peut contenir plusieurs lignes de réservation.
- Une réservation peut avoir plusieurs enregistrements de paiement.
- Les favoris et avis relient les utilisateurs aux hôtels.
- Chaque utilisateur possède au maximum une mémoire persistante de l’assistante.

Les règles de cohérence doivent être contrôlées côté serveur, notamment pour éviter les doubles réservations, les quantités négatives, les dates invalides et les accès non autorisés.

---

## Assistante IA

L’assistante virtuelle est intégrée au backend dans `backend/booking/assistant.py` et exposée par `POST /api/assistant/`.

### Fonctionnement

1. Le frontend transmet le message de l’utilisateur.
2. Le backend vérifie et limite la taille du message.
3. Le backend peut ajouter le contexte du catalogue et, pour un utilisateur authentifié, les informations autorisées de son compte.
4. Le backend transmet le contexte et l’historique utile au service OpenRouter.
5. La réponse est renvoyée au frontend.
6. Pour un utilisateur connecté, une mémoire conversationnelle peut être conservée dans `AssistantMemory`.

### Capacités prévues dans le code

- Aide à la navigation sur le site.
- Explication du fonctionnement de la recherche et des réservations.
- Réponses sur les informations du catalogue.
- Aide liée au compte authentifié, à partir du contexte privé fourni par le backend.
- Historique récent et résumé de mémoire propres à chaque utilisateur.
- Limitation de fréquence des requêtes.

### Configuration et limites

La variable `OPENROUTER_API_KEY` doit être configurée côté serveur pour activer les réponses IA. Des variables facultatives permettent de définir le modèle principal et le modèle de secours.

L’assistante ne doit pas être présentée comme un système qui effectue elle-même une réservation, un paiement ou une modification de compte. Elle guide l’utilisateur; les actions réelles passent par les fonctionnalités du site.

Sans clé API valide, avec un quota épuisé ou si le fournisseur est indisponible, le service peut répondre par une erreur temporaire. L’assistante distante ne doit donc pas être considérée comme garantie disponible en permanence.

---

## Carte et données géographiques

La carte utilise :

- **Leaflet** pour le moteur cartographique.
- **React Leaflet** pour l’intégration React.
- **OpenStreetMap** pour les tuiles de fond.

Les coordonnées géographiques sont stockées dans les champs `latitude` et `longitude` du modèle `Hotel`. Elles sont facultatives et validées par le backend.

Un hôtel sans coordonnées ne doit pas recevoir de position inventée. La précision de la carte dépend directement de la fiabilité des coordonnées enregistrées.

---

## Langues et thèmes

L’interface dispose de ressources françaises et anglaises avec i18next et react-i18next.

- Le français est la langue de repli.
- La préférence de langue est mémorisée dans le navigateur sous `hotelconnect_language`.
- Le thème clair ou sombre est mémorisé sous `hotelconnect_theme`.
- Les ressources de traduction se trouvent dans `frontend/src/i18n/locales/`.

La traduction de l’interface ne traduit pas automatiquement les contenus métier enregistrés dans la base : descriptions, noms d’hôtels, adresses, équipements et autres données peuvent rester dans leur langue d’origine.

---

## Installation locale

### Prérequis

- Python 3.12 recommandé pour correspondre à la configuration Render.
- Node.js 22 recommandé.
- npm.
- Git.

### 1. Récupérer le dépôt

```bash
git clone https://github.com/dekalhouse-svg/Hotel_ia.git
cd Hotel_ia
```

### 2. Installer et démarrer le backend

```bash
cd backend
python -m venv .venv
```

Activer l’environnement virtuel :

**Linux / macOS**

```bash
source .venv/bin/activate
```

**Windows PowerShell**

```powershell
.venv\Scripts\Activate.ps1
```

Installer les dépendances et préparer la base :

```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

L’API Django est alors disponible par défaut sur :

`http://127.0.0.1:8000`

### 3. Installer et démarrer le frontend

Dans un autre terminal :

```bash
cd frontend
npm install
npm run dev
```

Vite affiche l’adresse locale à ouvrir dans le navigateur, généralement :

`http://localhost:5173`

Pour relier le frontend à un backend local, vérifier la configuration du proxy Vite et la variable `VITE_API_PROXY_TARGET` si nécessaire.

---

## Configuration

Les variables sensibles doivent être définies dans l’environnement d’exécution, jamais commitées dans Git.

### Backend

Le fichier `backend/.env.example` donne un point de départ. Les principales variables sont :

| Variable | Utilité |
|---|---|
| `SECRET_KEY` | Clé secrète Django |
| `DEBUG` | Active ou désactive le mode debug |
| `ALLOWED_HOSTS` | Hôtes autorisés par Django |
| `DATABASE_URL` | URL de connexion à PostgreSQL |
| `CORS_ALLOWED_ORIGINS` | Origines frontend autorisées |
| `CSRF_TRUSTED_ORIGINS` | Origines de confiance CSRF |
| `OPENROUTER_API_KEY` | Clé d’accès au service IA |
| `OPENROUTER_MODEL` | Modèle principal facultatif |
| `OPENROUTER_FALLBACK_MODEL` | Modèle de secours facultatif |
| `SITE_URL` | Adresse publique du site transmise au fournisseur IA |

Sans `DATABASE_URL`, le projet utilise SQLite par défaut. En production, PostgreSQL est prévu.

### Frontend

| Variable | Utilité |
|---|---|
| `VITE_API_URL` | URL de base de l’API |
| `VITE_API_PROXY_TARGET` | Cible du proxy en développement |

Toute variable préfixée par `VITE_` intégrée au frontend est visible par les visiteurs. Ne jamais y placer une clé privée ou un secret.

---

## Déploiement

Le fichier `render.yaml` décrit deux services Render :

### API Django

- Service : `hotelconnect-ai-api`
- Runtime : Python.
- Répertoire racine : `backend`.
- Serveur : Gunicorn.
- Base de données : PostgreSQL via `DATABASE_URL`.
- Fichiers statiques : collectés par Django et servis avec WhiteNoise.

### Frontend React

- Service : `hotelconnect-ai-web`
- Runtime : site statique.
- Répertoire racine : `frontend`.
- Compilation : `npm install && npm run build`.
- Répertoire publié : `dist`.
- URL API définie par `VITE_API_URL`.

### Points à contrôler avant un déploiement réel

Le pipeline Render actuellement déclaré exécute `makemigrations booking`, `migrate` et `seed_demo` pendant le build backend. Cette stratégie doit être revue : les migrations doivent être générées et versionnées en développement, puis appliquées de manière contrôlée au déploiement. Il faut également éviter de recréer ou modifier des comptes de démonstration dans une base de production.

Les variables secrètes doivent être ajoutées dans Render. Ne jamais publier les valeurs de `SECRET_KEY`, `DATABASE_URL` ou `OPENROUTER_API_KEY`.

---

## Données de démonstration et hôtels africains

Le dépôt contient deux mécanismes de chargement distincts :

- `seed_demo` : données de démonstration initiales.
- `seed_african_hotels` : sélection éditoriale de dix établissements africains, mise à jour par slug.

La sélection documentée comprend :

- Royal Mansour Marrakech
- Giraffe Manor
- Wilderness Bisate
- &Beyond Ngorongoro Crater Lodge
- Sabi Sabi Earth Lodge
- Singita Boulders Lodge
- The Victoria Falls Hotel
- Four Seasons Resort Seychelles
- The Oyster Box
- The Twelve Apostles Hotel and Spa

Cette sélection n’est pas un classement objectif. Les références consultées sont détaillées dans [backend/AFRICAN_HOTELS.md](backend/AFRICAN_HOTELS.md).

**Attention :** la commande `seed_african_hotels` n’est pas lancée par le pipeline Render actuellement décrit. La présence des fiches dans une base locale ne prouve donc pas qu’elles existent en production. De plus, les chambres, tarifs et disponibilités de ces établissements ne sont pas tous vérifiés ou configurés. Ne pas activer de réservation réelle sur des données supposées.

---

## Vérifications

### Frontend

```bash
cd frontend
npm run build
```

Cette commande exécute la vérification TypeScript et compile l’application Vite.

### Backend

```bash
cd backend
python manage.py check
python manage.py test
```

Ces commandes vérifient la configuration Django et lancent les tests déclarés. L’état documenté du dépôt ne comporte pas encore de suite de tests automatisés complète : un résultat sans erreur ne remplace donc pas une recette fonctionnelle approfondie.

### Recette manuelle recommandée

- Ouvrir le site public sur mobile et ordinateur.
- Tester la recherche et les filtres.
- Vérifier les fiches et les coordonnées sur la carte.
- Créer un compte et se connecter.
- Tester les favoris, notifications et profil.
- Tester les réservations uniquement sur des chambres et disponibilités réellement configurées.
- Vérifier les permissions de l’administration.
- Tester l’assistante avec une clé API valide puis vérifier son comportement en cas d’indisponibilité.
- Tester les deux langues et les deux thèmes.
- Vérifier les erreurs réseau et les réponses API.

---

## Sécurité et précautions

- Ne jamais commiter de fichier `.env`, de mot de passe ou de clé API.
- Ne pas utiliser les comptes de démonstration comme comptes de production.
- Remplacer les secrets de développement avant toute mise en ligne réelle.
- Garder `DEBUG=0` en production.
- Restreindre les origines CORS et les hôtes autorisés aux domaines réellement utilisés.
- Vérifier les permissions sur chaque endpoint privé et administratif.
- Ne jamais faire confiance aux montants, dates ou disponibilités calculés uniquement dans le navigateur.
- Sauvegarder la base avant toute opération de migration ou de chargement de données.
- Ne pas lancer une commande de seed sur une base réelle sans avoir vérifié son effet.

---

## Limites et prochaines étapes

Les principaux points à terminer avant un lancement réel sont :

1. Choisir et documenter les destinations de lancement : démonstration initiale au Bénin ou sélection africaine.
2. Vérifier les établissements, leurs chambres, tarifs, équipements et disponibilités.
3. Définir comment charger et maintenir les données africaines en production.
4. Sécuriser les comptes et données de démonstration.
5. Corriger la stratégie de migrations Render.
6. Ajouter des tests automatisés backend et frontend.
7. Effectuer une recette complète sur mobile et ordinateur.
8. Finaliser la traduction des contenus métier si une expérience anglaise complète est attendue.
9. Optimiser le poids du bundle frontend.
10. Vérifier la disponibilité, les droits et la pérennité des images distantes.
11. Définir les besoins futurs de paiement en ligne avant d’intégrer un prestataire de paiement.

Le suivi détaillé des tâches se trouve dans [TASKS.md](TASKS.md). Les décisions techniques et l’état détaillé sont décrits dans [PROJECT_CONTEXT.md](PROJECT_CONTEXT.md) et [ARCHITECTURE.md](ARCHITECTURE.md).

---

## Documentation complémentaire

- [Contexte détaillé du projet — PROJECT_CONTEXT.md](PROJECT_CONTEXT.md)
- [Architecture technique — ARCHITECTURE.md](ARCHITECTURE.md)
- [Tâches et état d’avancement — TASKS.md](TASKS.md)
- [Historique des changements — CHANGELOG.md](CHANGELOG.md)
- [Références des hôtels africains — backend/AFRICAN_HOTELS.md](backend/AFRICAN_HOTELS.md)
- [Consignes pour les contributeurs et agents — AGENTS.md](AGENTS.md)

---

**HotelConnect AI — Groupe 3**  
Projet de développement web.
