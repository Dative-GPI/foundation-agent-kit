---
name: verifying-changes
description: Vérifie les changements de la branche comme la CI (conventions sur les lignes ajoutées, tests d'acceptation figés, puis les étapes déclarées par le dépôt dans .claude/foundation.toml : build, lint, types, tests), en ne lançant que ce que le diff touche. À utiliser avant un commit de fin de tâche, avant d'ouvrir ou de mettre à jour une PR, ou quand on demande de vérifier, tester ou valider.
argument-hint: "[--plan] [--all] [--skip NOM] [--base REF] [--report FICHIER]"
allowed-tools: Bash(python3 ${CLAUDE_PLUGIN_ROOT}/scripts/verify.py *)
---

# Vérifier les changements

Une seule commande :

```bash
python3 ${CLAUDE_PLUGIN_ROOT}/scripts/verify.py $ARGUMENTS
```

- La base est `merge-base(HEAD, [repo] base)`. Faire `git fetch origin` avant si la branche est ancienne ; `--base <ref>` pour une branche empilée.
- `--plan` montre les étapes et leur raison sans rien lancer ; `--all` lance tout.
- Logs complets dans `.verify-logs/<étape>.log` ; en cas d'échec, le script affiche les lignes d'erreur.
- `--report <fichier>` écrit le tableau Markdown à coller dans la PR.
- `--skip <étape>` seulement quand l'outillage manque (Docker absent…) : le dire dans la PR. Une étape sautée n'est pas une étape verte.

Le dépôt déclare ses étapes dans `.claude/foundation.toml` (`[[verify.steps]]`). Sans ce fichier, seules les conventions et la garde des tests d'acceptation tournent : le signaler et proposer `/foundation-workflow:setting-up-repo`.

## Boucle de correction

1. Lancer le script.
2. S'il échoue : lire le log de l'étape, corriger la cause, relancer.
3. Après trois échecs sur la même erreur, s'arrêter et rapporter : l'erreur exacte, ce qui a été tenté, l'hypothèse restante.

Une erreur dans un fichier que la branche ne touche pas existe probablement sur la base : le vérifier dans un worktree de la base (`git worktree add`), puis la signaler au lieu de la corriger ici.

## Ce que le script ne prouve pas

- Le comportement non couvert par un test : ajouter le test qui échoue sans le changement.
- Le rendu visuel, la performance, une migration de données sur un vrai volume.
- L'impact sur les consommateurs d'une API publique : chercher les usages et les lister dans la PR.
