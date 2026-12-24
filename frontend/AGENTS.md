# Frontend HotelConnect AI

## Périmètre

Intervenir dans `frontend/` pour les tâches d’interface. Consulter les contrats de l’API si nécessaire, sans modifier le backend sauf demande explicite.

## Organisation

- `src/App.tsx` contient l’interface publique et l’espace client.
- `src/AdminApp.tsx` contient l’interface d’administration, accessible sur `/administration`.
- `src/style.css` et `src/admin.css` regroupent les styles des interfaces.
- `public/` contient les ressources statiques.
- `VITE_API_URL` permet de choisir l’URL de l’API. Conserver les contrats existants et ne pas intégrer de secrets au code.

## Vérification

- Exécuter `npm run build` depuis `frontend/` après les modifications.
- Lancer l’interface avec `npm run dev` et vérifier les parcours concernés sur le port indiqué par Vite.
- Préserver l’affichage mobile, les libellés français et l’accessibilité des commandes.
