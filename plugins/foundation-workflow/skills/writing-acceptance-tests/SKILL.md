---
name: writing-acceptance-tests
description: Fait écrire les tests d'acceptation d'une spec par l'agent acceptance-test-writer, en contexte neuf et avant toute implémentation. À utiliser quand une spec est prête et qu'on demande d'écrire ses tests d'acceptation, ou avant d'implémenter une fonctionnalité qui n'en a pas.
argument-hint: "<chemin de la spec>"
disable-model-invocation: true
---

# Écrire les tests d'acceptation d'une spec

Entrée : `$ARGUMENTS`, le chemin de la spec (`docs/specs/<id>.md`).

1. Lire la spec. Si un critère d'acceptation n'est pas vérifiable (pas de résultat observable, valeur floue), s'arrêter et lister les questions : un test ne comble pas un trou de spec.
2. Vérifier qu'aucune implémentation de la spec n'est en cours sur la branche (`git diff --stat` contre la base). Les tests s'écrivent avant le code.
3. Lancer l'agent `acceptance-test-writer` avec : le chemin de la spec, le dossier cible (`tests/acceptance/<id>/` ou ce que dit `[acceptance] paths` de `.claude/foundation.toml`), et le `CLAUDE.md` du dépôt. Ne lui transmettre aucune idée d'implémentation.
4. Lancer les tests écrits : ils doivent **compiler et échouer** pour la bonne raison (fonctionnalité absente), pas pour une erreur de préparation. Un test qui passe déjà prouve que le critère existe déjà, ou que le test ne teste rien : le signaler.
5. Commiter seuls ces tests : `test(<id>): tests d'acceptation`, et les présenter pour relecture humaine avec, pour chaque critère, le test qui le couvre.

L'implémentation ne commence qu'après cette relecture. Ensuite, ces fichiers sont figés.
