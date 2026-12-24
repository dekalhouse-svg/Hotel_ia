# Architecture

## Vue d’ensemble

```text
Navigateur
  └─ Frontend React + TypeScript + Vite (site statique Render)
       ├─ /administration → AdminApp
       ├─ autres routes → App (site public et espace client)
       ├─ Leaflet → tuiles OpenStreetMap et positions API
       └─ /api → API Django REST Framework
                     └─ SQLite local ou PostgreSQL configuré par DATABASE_URL
```

## Frontend

- `src/main.tsx` initialise le thème puis monte `AdminApp` sur le chemin `/administration`; sinon il monte `App`.
- `src/App.tsx` porte l’interface publique, recherche, fiches, carte, espaces liés au compte et étapes de réservation.
- `src/AdminApp.tsx` porte les tableaux de bord et formulaires admin.
- `src/components/` regroupe les contrôles partagés (langue, thème, cartes et cartes hôtel).
- `src/i18n/index.ts` configure i18next. Les ressources sont dans `src/i18n/locales/{fr,en}` avec les espaces `common`, `public` et `admin`.
- `src/style.css` et `src/admin.css` définissent les styles. Garder les thèmes et adaptations mobile cohérents entre les deux applications.
- Vite utilise `VITE_API_PROXY_TARGET` pour la cible de proxy locale. `VITE_API_URL` configure la base API côté application et en production.

## Backend et API

- `config/settings.py` configure Django, DRF, CORS, bases et fichiers statiques.
- `config/urls.py` monte les routes backend sous `/api/`.
- `booking/urls.py` expose les routes publiques et admin. `booking/views.py` contient les vues métier et `booking/serializers.py` les contrats de sérialisation.
- `booking/admin_api.py` gère tableaux et modifications admin; les endpoints admin utilisent `EmailBasicAuthentication` et `IsAdminUser`.
- `booking/models.py` est la source de vérité pour hôtels, chambres, inventaire, réservations, lignes, paiements, favoris, avis et notifications.
- Les commandes `seed_demo` et `seed_african_hotels` sont distinctes. La seconde met à jour les dix fiches africaines par slug.

## Modèle de réservation et géolocalisation

- Un hôtel (`Hotel`) possède des types de chambre (`RoomType`), des unités physiques (`HotelRoom`) et un inventaire par date (`Inventory`).
- Une réservation (`Booking`) appartient à un client et un hôtel; ses lignes décrivent type, quantité, tarif, nuits et unité attribuée.
- Les dates, tarifs, disponibilités, droits et totaux doivent être validés par le backend. Le navigateur n’est pas une autorité métier.
- `Hotel.latitude` et `Hotel.longitude` sont des `DecimalField` à six décimales, nullable. La liste admin les expose et l’API admin valide les plages géographiques avant sauvegarde.
- Les marqueurs de carte utilisent les positions renvoyées par l’API. Le cadrage s’ajuste aux positions connues; une fiche sans coordonnées ne doit pas recevoir de position fabriquée.

## Langue, thème et contenu

- La langue d’interface est mémorisée dans `localStorage` sous `hotelconnect_language`; français est le fallback.
- Le thème clair/sombre est mémorisé sous `hotelconnect_theme` et appliqué via l’attribut `data-theme` sur le document.
- La traduction i18n couvre l’interface, pas les valeurs de contenu (hôtels, adresses, équipements, notifications) venues de la base.
- Les photos d’hôtels sont des URL distantes; vérifier disponibilité, source et autorisation avant de les intégrer ou remplacer.

## Environnements et déploiement

- Local : SQLite par défaut, API Django et frontend Vite. Le proxy local peut être dirigé vers un backend local avec `VITE_API_PROXY_TARGET`.
- Production déclarée : Render pour API et frontend, PostgreSQL via `DATABASE_URL`.
- `render.yaml` applique actuellement les migrations après `makemigrations booking`, puis exécute `seed_demo`; il ne lance pas le seed africain. Toute évolution de ce pipeline doit être validée pour ne pas modifier une base de production par surprise.
- Aucun stockage distant de médias n’est configuré dans le dépôt.

## Tests et garde-fous

- Frontend : `npm run build`; aucune dépendance de test frontend ni suite automatisée n’est actuellement déclarée.
- Backend : `python manage.py check` et `python manage.py test`; aucun module de test n’a été trouvé dans l’état relevé.
- Ajouter les tests correspondant aux nouvelles règles métier, APIs et parcours utilisateur. Faire une vérification manuelle navigateur pour les interfaces, responsive et accessibilité.
- Toute migration doit être versionnée, idempotente dans ses réparations et vérifiée sur une base locale avant déploiement.
