# Tâches et état du projet

Ce fichier décrit l’état connu du dépôt. Une case cochée signifie que le code existe; elle ne signifie pas que la fonctionnalité a été déployée en production.

## Livré dans le dépôt

- [x] Interface publique et administration React/TypeScript.
- [x] Ressources d’interface français/anglais et préférence de langue mémorisée.
- [x] Thème clair/sombre mémorisé.
- [x] Parcours de réservation en plusieurs étapes et affichage des hôtels sur une carte Leaflet.
- [x] Sélection de dix hôtels africains avec photos distantes, coordonnées et commande de seed idempotente.
- [x] Édition admin de l’adresse et des coordonnées avec validation API.
- [x] Migration qui répare la colonne `request_key` si elle manque physiquement.
- [x] Contrôle de la compilation frontend, `manage.py check`, parité des clés i18n et appels API admin pour le dernier lot.

## Priorité haute — avant un lancement réel

- [ ] **Choisir la source de vérité pour les destinations** : démonstration Bénin du README/`seed_demo` ou sélection africaine; mettre à jour le README, les textes et les données pour refléter le choix.
- [ ] **Renseigner et vérifier chaque établissement publiable** : chambres, capacités, tarifs, disponibilité, équipements et coordonnées; ajouter les sources et la date de vérification. Ne pas activer une réservation avec des valeurs supposées.
- [ ] **Décider et réaliser le chargement de production** de la sélection africaine. Vérifier l’environnement et sauvegarder la base avant toute opération; le déploiement Render actuel lance uniquement `seed_demo`.
- [ ] **Sécuriser la configuration de démonstration en production** : revoir les comptes/identifiants de démo et la réexécution de `seed_demo` à chaque build Render; ne pas publier de mots de passe par défaut.
- [ ] **Définir une stratégie de migrations de production** : générer les migrations en développement, les versionner, puis appliquer uniquement `migrate` au déploiement après revue.

## Qualité et dette technique

- [ ] Ajouter une suite backend Django : permissions, réservation/inventaire, sérialisation, validation des coordonnées et idempotence du seed africain.
- [ ] Ajouter une suite frontend pour recherche, langue, thème, carte et formulaire d’administration; définir un outil de test avant d’ajouter un script npm.
- [ ] Effectuer une recette manuelle documentée en français/anglais, clair/sombre, clavier et mobile; couvrir réservation, erreurs API et données vides.
- [ ] Traduire les contenus métier venant du backend si l’expérience anglaise doit être complète.
- [ ] Réduire ou découper le bundle initial, puis mesurer le build et le chargement réel.
- [ ] Revoir les droits et la pérennité des URL de photos; remplacer les liens fragiles par des ressources autorisées et maîtrisées si nécessaire.
- [ ] Mettre à jour le README pour décrire les routes, les prérequis, les commandes de seed, les tests et les limites actuelles.

## Règle de clôture

Avant de cocher une tâche : satisfaire ses critères d’acceptation, exécuter les contrôles automatisés et manuels pertinents, mettre à jour la documentation et noter les limites restantes. Une fonctionnalité présente localement n’est pas considérée comme déployée.
