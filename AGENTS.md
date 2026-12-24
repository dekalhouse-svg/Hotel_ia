# Consignes pour les agents — HotelConnect AI

Ces consignes s’appliquent à tout le dépôt. `frontend/AGENTS.md` les complète pour le frontend.

## Avant de modifier le projet

1. Lire ce fichier, puis les consignes du dossier concerné.
2. Lire `PROJECT_CONTEXT.md`, `ARCHITECTURE.md` et les tâches pertinentes de `TASKS.md`.
3. Examiner `git status` avant toute modification. Ne pas effacer, remplacer ou reformater les changements déjà présents sans rapport avec la demande.
4. Reformuler la demande en critères observables. Lire le code, les contrats API, modèles, tests et migrations qui couvrent réellement ces critères. Éviter de parcourir tout le dépôt sans raison.
5. Si une ambiguïté empêche une décision produit ou un changement risqué, demander une précision. Pour les choix d’implémentation ordinaires, retenir l’option cohérente avec le produit et la documenter si nécessaire.

## Qualité du produit et des interfaces

- Concevoir une plateforme hôtelière crédible, chaleureuse et soignée. L’interface doit évoquer le voyage et l’hospitalité, pas un tableau de bord générique d’IA.
- Ne pas ajouter sans demande de l’utilisateur : dégradés violets/bleus génériques, lueurs décoratives, verre dépoli, robots, logos d’IA, bulles de chat omniprésentes ou cartes standardisées sans hiérarchie éditoriale.
- Privilégier une typographie lisible, des photos pertinentes, une hiérarchie claire, des couleurs cohérentes avec la marque et des états utiles (chargement, erreur, vide, succès).
- Traiter les affichages mobile et bureau. Respecter les préférences de mouvement réduit, les contrastes, la navigation clavier, les libellés accessibles et les zones cliquables.
- Ne jamais inventer prix, notes, disponibilité, équipements, avis, coordonnées ou déclarations commerciales. Signaler les données manquantes; sourcer les informations réelles ajoutées et documenter les références dans le projet.
- Garder les textes de l’interface dans les ressources i18n françaises et anglaises. Ne pas laisser de libellés codés en dur dans un seul composant.

## Mise en œuvre

- Décrire les critères d’acceptation avant de coder et respecter le périmètre demandé.
- Préserver les contrats d’API, les règles d’autorisation et les données existantes. Ne modifier le backend pour une tâche frontend que si la demande l’exige ou si un blocage a été vérifié.
- Valider les données côté serveur, surtout pour les réservations, droits admin, montants et coordonnées géographiques. Une validation navigateur seule ne suffit pas.
- Ne pas ajouter de dépendance si les outils déjà présents conviennent. Ne jamais inscrire de secret, mot de passe, jeton ou donnée personnelle dans le code ou les documents.
- Pour un changement de schéma, créer une migration Django vérifiable et compatible avec la base configurée. Ne pas modifier une migration déjà appliquée comme unique moyen de corriger une base existante.
- Conserver les règles métier côté backend; le frontend ne doit pas être la source de vérité pour tarifs, disponibilité, autorisations ou total de réservation.

## Vérifications obligatoires

Une tâche n’est terminée que lorsque ses critères d’acceptation sont satisfaits, les vérifications pertinentes passent et la documentation est à jour.

- Frontend : depuis `frontend/`, exécuter `npm run build`. Vérifier les parcours touchés dans le navigateur, les états d’erreur/vide et les tailles mobile et bureau.
- Backend : depuis `backend/`, exécuter `python manage.py check` et `python manage.py test`. Pour une migration, vérifier aussi `python manage.py makemigrations --check --dry-run` et appliquer la migration à une base locale de test.
- Ajouter ou mettre à jour des tests de régression pour chaque comportement modifié. Si aucune infrastructure de test n’existe dans la zone touchée, créer une couverture adaptée quand c’est raisonnable; sinon indiquer précisément le contrôle manuel réalisé et le manque restant.
- Pour le frontend bilingue, vérifier français et anglais, cohérence des clés i18n, thème clair/sombre, clavier, focus et responsive.
- Pour une API, vérifier permissions, succès, validation invalide et effets en base sur une base locale; ne pas lancer ces vérifications contre une base de production.
- Ne jamais déclarer un travail terminé si une vérification échoue ou n’a pas été exécutée. Distinguer clairement réussite, avertissement et vérification non faite.

## Documentation et état des tâches

- Mettre à jour `TASKS.md` quand l’état ou les priorités changent.
- Mettre à jour `ARCHITECTURE.md` pour toute évolution des responsabilités, flux, modèles ou contrats.
- Ajouter une entrée à `CHANGELOG.md` pour les changements visibles, fonctionnels, de données ou de déploiement.
- Mettre à jour `PROJECT_CONTEXT.md` quand les objectifs, capacités, limites ou environnements changent.
- Dans le compte rendu final, donner le changement livré, les contrôles exécutés et leurs résultats, les limites restantes et les commandes de reprise utiles. Ne pas prétendre qu’une donnée a été publiée ou qu’un déploiement a eu lieu sans l’avoir fait.
- Ne pas créer de commit ni pousser de branche sans demande explicite.
