---
name: implementing-changes
description: Implémente une spec ou un correctif dans un dépôt Foundation en suivant le cycle du kit (tests d'acceptation figés, petites étapes, vérification, relecture, PR). À utiliser quand on demande d'implémenter une fonctionnalité, une spec ou un correctif.
argument-hint: "<chemin de la spec ou description du correctif>"
---

# Implémenter un changement

Entrée : `$ARGUMENTS`.

## 1. Comprendre avant d'écrire

- Lire le `CLAUDE.md` du dépôt, la spec et le skill `development-workflow`. Pour du .NET, `foundation-dotnet:dotnet-standards` ; pour du Vue, `foundation-vue:vue-standards`.
- Trouver dans le dépôt une fonctionnalité voisine qui respecte les règles et s'en servir de modèle. Si le voisin viole une règle écrite, la règle gagne.
- Fonctionnalité : la spec est `ready` (sinon `/foundation-workflow:writing-specs`) et ses tests d'acceptation existent et sont relus (sinon `/foundation-workflow:writing-acceptance-tests`).
- Conditions d'arrêt : spec contradictoire ou critère impossible tel qu'écrit, changement nécessaire dans une bibliothèque externe que la spec n'a pas prévu, migration générée avec des opérations inattendues, action interdite demandée. S'arrêter, committer le travail en cours sur la branche sans PR, et rapporter l'étape, la cause, ce qui a été tenté et la décision attendue.
- Correctif : écrire d'abord le test qui reproduit le bug et le voir échouer.

## 2. Branche

`git fetch origin` puis une branche `features/<sujet>` ou `fixes/<sujet>` depuis la base de `.claude/foundation.toml`.

## 3. Implémenter par petites étapes

- Faire passer un critère à la fois. Après chaque étape, lancer les tests concernés.
- Ajouter les tests unitaires de la logique écrite (middleware, calcul, conversion).
- Ne pas toucher aux fichiers de `tests/acceptance/`. Un test qui paraît faux : s'arrêter, écrire le désaccord, demander un arbitrage.
- Rester dans le périmètre de la spec. Un problème vu en passant se note dans la PR, il ne se corrige pas ici.

## 4. Vérifier, relire, livrer

1. `/foundation-workflow:verifying-changes --report .verify-logs/report.md` jusqu'au vert, selon la boucle de correction (trois échecs sur la même erreur : s'arrêter et rapporter).
2. `/foundation-workflow:reviewing-changes` (règles et preuves des critères) ; corriger les constats bloquants, puis revérifier. Deux tours au plus ; au-delà, PR en brouillon avec les points restants.
3. Un raccourci laissé dans le code (contournement, code déprécié) a son ticket de dette dans l'outil de suivi de l'équipe, cité en commentaire à l'endroit du raccourci et dans la PR.
4. Commits `type(portée): résumé`, push de la branche, PR vers la base avec la description de `references/git-and-pr.md` du skill `development-workflow`. Le merge reste humain.
