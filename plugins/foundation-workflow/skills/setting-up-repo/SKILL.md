---
name: setting-up-repo
description: Installe le kit dans un dépôt Foundation (application, extension ou bibliothèque) - CLAUDE.md, .claude/settings.json, .claude/foundation.toml, checks propres au dépôt - à partir des modèles du kit et de ce que le dépôt contient vraiment. À utiliser quand on demande de configurer le kit, d'outiller un dépôt pour les agents ou de créer son CLAUDE.md.
disable-model-invocation: true
---

# Installer le kit dans un dépôt

Les modèles sont dans `${CLAUDE_PLUGIN_ROOT}/templates/`. Ils se recopient puis s'adaptent : rien n'y est vrai pour un dépôt donné avant vérification.

## 1. Inventaire

- Langages et projets : `*.sln`, `*.csproj` (et leur `TargetFramework`), `package.json` (workspaces), `Directory.Packages.props`.
- Commandes réelles de la CI (`azure-pipelines.yml`, `.github/workflows/`) : build, lint, types, tests, et ce qu'elles exigent (Docker, base de données, image).
- Branche de base (`git symbolic-ref refs/remotes/origin/HEAD`, branche visée par les PR récentes).
- Configuration agent déjà présente (`CLAUDE.md`, `AGENTS.md`, `.claude/`) : la garder, en retirer ce que le kit fournit désormais (skills de workflow, moteur de conventions, verify).

## 2. Fichiers à créer ou compléter

| Fichier | Modèle | Contenu |
|---|---|---|
| `CLAUDE.md` | `templates/CLAUDE.md` | Rôle du dépôt, carte des projets et dépendances autorisées, commandes, pièges. Court : il est chargé à chaque session. |
| `.claude/settings.json` | `templates/settings.json` | Marketplace du kit épinglée sur un tag, plugins activés, permissions propres au dépôt. |
| `.claude/foundation.toml` | `templates/foundation.dotnet.toml`, `templates/foundation.vue-lib.toml` | Base, packs de conventions, étapes de vérification, chemins des tests d'acceptation. |
| `.claude/checks.py` | `templates/checks.py` | Checks propres au domaine du dépôt (facultatif). |
| `.claude/rules/*.md` | — | Règles propres au dépôt, avec `paths:` pour ne se charger que sur les fichiers concernés. |

## 3. Vérifier

- `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/verify.py --plan --all` : chaque étape correspond à une commande de la CI.
- `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/conventions.py --list` : les checks attendus sont actifs.
- `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/conventions.py --all <quelques fichiers représentatifs>` : un check qui signale du code existant conforme est mal écrit ; le corriger avant de l'activer.
- Ajouter à la CI du dépôt `python3 <kit>/plugins/foundation-workflow/scripts/guard_acceptance.py --base <base>` et `conventions.py --base <base>`.

Livrer le tout dans une PR `chore(agents): installation du kit`.
