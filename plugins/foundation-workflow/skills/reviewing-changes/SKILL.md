---
name: reviewing-changes
description: Fait relire la branche courante, ou une PR, par l'agent change-reviewer, dans un contexte neuf, contre les règles du dépôt et du kit (architecture, sécurité, tests, conventions, impact consommateurs). À utiliser quand on demande une review, une relecture ou un contrôle de conformité, et avant d'ouvrir une PR.
argument-hint: "[<branche ou ref à relire>]"
---

# Relire des changements

Entrée : `$ARGUMENTS` (vide : la branche courante).

1. **Préparer.** `git fetch origin`. La base est `[repo] base` de `.claude/foundation.toml` (défaut `origin/main`). Pour relire une autre branche sans toucher l'arbre de travail : `git worktree add ../review-<nom> <ref>`.
2. **Relire.** Lancer l'agent `change-reviewer` avec le répertoire, la base, et le chemin d'un checkout de consommateur s'il en existe un à côté du dépôt (une bibliothèque relue sans son consommateur : le dire, l'impact ne sera pas mesuré).
3. **Restituer.** Les constats tels quels, regroupés par fichier, bloquants d'abord, puis l'impact consommateurs. Retirer un constat que la lecture du code infirme, en le disant ; ne pas en ajouter de mémoire.
4. **Nettoyer.** `git worktree remove ../review-<nom>` le cas échéant.

La relecture ne modifie rien, n'approuve rien et ne merge rien.
