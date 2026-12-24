# Contexte du projet

## Produit

HotelConnect AI est une plateforme de découverte et de réservation d’hébergements. Le dépôt contient un prototype React/Django : parcours public, espace client, administration, recherche d’hôtels, carte et réservation avec règlement sur place. Le nom « AI » fait partie du nom de produit; l’assistant distant et le paiement en ligne ne sont pas des capacités livrées.

Le `README.md` décrit encore la démonstration initiale centrée sur Cotonou, Abomey-Calavi et Porto-Novo. Le code et les données incluent maintenant aussi une sélection éditoriale de dix hôtels en Afrique. Garder cette différence visible jusqu’à la mise à jour du README et à la décision produit sur les destinations de lancement.

## Capacités présentes

- Frontend React + TypeScript + Vite. L’interface publique est la route par défaut; l’administration est accessible sur `/administration`.
- Langues de l’interface : français et anglais, avec i18next et préférence locale persistée. Les noms, descriptions et autres contenus fournis par l’API ne sont pas traduits automatiquement.
- Thème clair et sombre conservé dans le navigateur.
- Recherche et fiches d’hôtels, parcours de réservation en étapes, cartes Leaflet avec fond OpenStreetMap et marqueurs d’hôtels géolocalisés.
- Administration avec tableaux de bord, hôtels, réservations, chambres et utilisateurs; l’édition des hôtels inclut photo, adresse, latitude et longitude.
- Backend Django REST Framework avec comptes, hôtels, chambres, inventaire, réservations, favoris, avis, notifications et enregistrements de paiement.
- Démonstration initiale chargée par `seed_demo`; sélection africaine gérée séparément par `seed_african_hotels` (création/mise à jour par slug).

## Données de la sélection africaine

Les fiches sont : Royal Mansour Marrakech, Giraffe Manor, Wilderness Bisate, &Beyond Ngorongoro Crater Lodge, Sabi Sabi Earth Lodge, Singita Boulders Lodge, The Victoria Falls Hotel, Four Seasons Resort Seychelles, The Oyster Box et The Twelve Apostles Hotel and Spa.

Le choix est éditorial, pas un classement objectif. Les photos sont référencées par URL distante. Des tarifs, notes, équipements et types de chambre non vérifiés ne sont pas inventés. Les coordonnées sont stockées avec six décimales; la carte ne peut être plus précise que les coordonnées source.

`backend/AFRICAN_HOTELS.md` contient les références consultées. La commande de seed est idempotente sur les slugs. Elle ne doit être exécutée que sur la base prévue. Le déploiement Render décrit dans `render.yaml` ne lance pas encore cette commande; la présence des dix fiches dans une base locale ne signifie pas qu’elles sont déjà présentes en production.

## Environnements et commandes

- Backend : `backend/`, Django et DRF. Par défaut, SQLite dans `backend/db.sqlite3`; `DATABASE_URL` choisit PostgreSQL si défini. Fuseau horaire configuré : `Africa/Porto-Novo`.
- Frontend : `frontend/`. `VITE_API_URL` configure l’API. En développement, `/api` est relayé par Vite; `VITE_API_PROXY_TARGET` remplace la cible de proxy.
- Déploiement : `render.yaml`, frontend statique Render et API Django Render, PostgreSQL configuré via `DATABASE_URL`.
- Vérifications frontend : `cd frontend && npm run build`.
- Vérifications backend : `cd backend && python manage.py check && python manage.py test`.
- Seed local africain : depuis `backend/`, `python manage.py seed_african_hotels` après migrations.

Les dépendances frontend n’ont pas encore de script de test déclaré. Aucun fichier de tests backend n’a été trouvé lors du relevé du dépôt. Le build, `manage.py check` et des contrôles API manuels ont été exécutés pour le dernier lot de changements, mais cela ne remplace pas une suite de tests automatisés.

## Limites et risques connus

- Les hôtels africains n’ont pas de chambres, tarifs et disponibilités vérifiés; la réservation reste à configurer pour eux.
- Les contenus métier reçus de l’API sont principalement en français même quand l’interface est anglaise.
- Les photos distantes dépendent des serveurs tiers et de leurs conditions de réutilisation.
- Le bundle frontend produit lors du dernier build faisait environ 532 Ko minifiés; Vite a signalé le dépassement de son seuil de 500 Ko.
- `render.yaml` appelle `makemigrations booking` pendant le build et exécute `seed_demo`. Il faut clarifier la stratégie de migrations de déploiement et éviter de réinitialiser des comptes ou données de démonstration en production.
- Le README contient des comptes de démonstration et une description initiale qui ne représentent plus toutes les fonctions et données actuelles. Ne pas traiter ces comptes comme des identifiants de production.
