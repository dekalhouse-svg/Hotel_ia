# Changelog

Les changements non publiés sont regroupés sous `Unreleased`. Les dates ou versions ne sont ajoutées qu’au moment d’une publication réelle.

## Unreleased

### Ajouté

- Interface française et anglaise avec préférence de langue conservée dans le navigateur.
- Thème clair/sombre mémorisé sur les pages publiques et d’administration.
- Sélection éditoriale de dix hôtels africains, avec photos distantes, fiches modifiables et coordonnées cartographiques. Le chargement est assuré par `python manage.py seed_african_hotels`.
- Cadrage de la carte sur les hôtels connus et coordonnées affichées dans les marqueurs/fiches.
- Champs de latitude et longitude dans l’éditeur d’hôtel, avec validation des plages côté API.
- Documents de contexte, tâches, architecture et consignes pour les futurs contributeurs.

### Modifié

- Parcours public de découverte et de réservation, navigation et libellés traduits.
- Bandeau d’accueil avec rotation des photos des hôtels africains.
- Administration traduite et contrôles d’hôtel adaptés aux coordonnées géographiques.
- Proxy API de développement Vite configurable avec `VITE_API_PROXY_TARGET`.

### Corrigé

- Ajout d’une migration de réparation idempotente pour créer la colonne `booking.request_key` sur une base où l’ancienne migration d’état ne l’avait pas créée physiquement.
- L’administration peut charger la liste des réservations sur les bases réparées.

### À surveiller

- Le dernier build Vite a signalé un bundle JavaScript de 532 Ko, au-dessus du seuil d’avertissement de 500 Ko.
- Les dix hôtels n’ont pas encore de chambres, tarifs ou équipements vérifiés; ils ne doivent pas être présentés comme réservables avant leur configuration.
- La commande de déploiement Render n’exécute actuellement que `seed_demo`; elle ne charge pas les dix hôtels africains.
