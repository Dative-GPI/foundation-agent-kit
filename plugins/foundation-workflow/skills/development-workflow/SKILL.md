---
name: development-workflow
description: Règles de travail communes à tous les dépôts Foundation (plateforme, bibliothèques, extensions) : cycle spec → tests d'acceptation → implémentation → vérification → relecture → PR, ce qu'un agent ne fait jamais, preuves attendues dans une PR. À lire avant de commencer une fonctionnalité, un correctif ou une PR dans un dépôt qui active le kit.
---

# Workflow de développement Foundation

Ces règles valent pour tout dépôt qui active `foundation-workflow`. Le `CLAUDE.md` du dépôt et ses `.claude/rules/` ajoutent ce qui est propre au dépôt ; en cas de conflit, le dépôt l'emporte sur le kit, et une règle écrite l'emporte sur le code existant (ne pas copier un voisin qui la viole).

## Le cycle

1. **Spec** (`/foundation-workflow:writing-specs`). Une fonctionnalité part d'une spec écrite dans le dépôt (`docs/specs/<id>.md`, gabarit du kit) : contexte, critères d'acceptation `CA-n` au format Étant donné / Quand / Alors, contrat du service, hors-périmètre, zéro question ouverte. Un humain la déclare prête. Pas de spec prête, pas d'implémentation.
2. **Tests d'acceptation, avant le code.** Un rédacteur séparé, en contexte neuf (`/foundation-workflow:writing-acceptance-tests`, agent `acceptance-test-writer`), traduit chaque critère en test, sans connaître l'implémentation. Un humain relit ces tests avant le début de l'implémentation. Ils arrivent dans un commit ou une PR à part, puis restent figés.
3. **Implémentation** (`/foundation-workflow:implementing-changes`). L'implémenteur fait passer les tests d'acceptation sans les modifier. Il ajoute les tests unitaires de sa logique. S'il pense qu'un test d'acceptation est faux, il s'arrête, décrit le désaccord, et un humain arbitre.
4. **Vérification** (`/foundation-workflow:verifying-changes`) : conventions, build, tests, comme la CI, avec le rapport à coller dans la PR.
5. **Relecture en contexte neuf** (`/foundation-workflow:reviewing-changes`) : deux agents qui n'ont pas écrit le code, en parallèle. `change-reviewer` relit le diff contre les règles ; `acceptance-verifier` vérifie que chaque critère est réalisé et prouvé. Deux tours de relecture au plus : au-delà, les points restants vont dans la PR, ouverte en brouillon.
6. **PR.** Revue et merge humains. La CI produit le rapport de preuve qui fait foi ; celui de l'agent est indicatif.

Un correctif suit le même chemin en plus court : le test qui reproduit le bug d'abord, vu en échec, puis la correction.

## Ce qu'un agent ne fait jamais

- Pousser sur une branche protégée (`main`, `dev`…), forcer un push, merger, approuver une PR, créer un tag, publier un paquet. Le hook `guard_git.py` du kit refuse ces commandes.
- Modifier un test d'acceptation figé (hook `guard_acceptance.py` en session, contrôle `--base` en CI).
- Obtenir un vert en trichant : supprimer, désactiver ou ignorer un test ; affaiblir une assertion ; `any`, `as unknown as`, `@ts-ignore`, `#pragma warning disable` ou `!` pour faire taire le compilateur ; désactiver une règle de lint ou de convention ; marquer un test comme échec connu.
- Laisser une « prochaine itération », un `TODO` sans ticket ou du code mort : finir proprement, ou s'arrêter et le dire.
- Ajouter une dépendance tierce sans le justifier dans la PR (licence, maintenance, alternative sans dépendance).
- Écrire un secret, une chaîne de connexion ou une donnée personnelle dans le code, la configuration commitée, les logs ou une PR.

## Boucle de correction

Après trois échecs sur la même erreur, s'arrêter et rapporter : l'erreur exacte, ce qui a été tenté, l'hypothèse restante. Une erreur qui existe déjà sur la branche de base se signale, elle ne s'embarque pas dans une PR hors sujet.

## Git et PR

Voir [references/git-and-pr.md](references/git-and-pr.md) : branches, commits, contenu d'une PR, impact consommateurs.

## Tests et preuves

Voir [references/tests-and-proofs.md](references/tests-and-proofs.md) : niveaux de test, tests d'acceptation figés, couverture et mutation, ce que prouve le rapport de CI. Les règles propres à .NET et à Vue sont dans les plugins `foundation-dotnet` et `foundation-vue`.

## Commentaires

Un commentaire dit ce que fait le code et pourquoi, jamais son histoire (« nouveau », « refactorisé », « avant on faisait… ») : l'historique est dans git.
