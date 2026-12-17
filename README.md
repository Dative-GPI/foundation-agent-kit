# foundation-agent-kit

Les standards de développement de DAT'Foundation, livrés comme plugins [Claude Code](https://code.claude.com/docs/en/plugins/components). Un dépôt qui les active (la plateforme, une bibliothèque, ou une extension écrite par une autre équipe) donne à ses agents le même workflow, les mêmes conventions et les mêmes garde-fous que les nôtres.

Le kit porte le **comment** (workflow, conventions communes, scripts de vérification). Chaque dépôt garde le **quoi** : son `CLAUDE.md`, ses règles métier, ses commandes de build et de test.

## Contenu

| Plugin | Pour qui | Contient |
|---|---|---|
| `foundation-workflow` | Tout dépôt | Skills `development-workflow`, `writing-specs`, `writing-acceptance-tests`, `implementing-changes`, `verifying-changes`, `reviewing-changes`, `setting-up-repo` ; agents `acceptance-test-writer`, `acceptance-verifier` et `change-reviewer` ; hooks de conventions, de garde git et de tests d'acceptation figés ; modèles de configuration |
| `foundation-dotnet` | Back-end .NET | Skill `dotnet-standards` (architecture, sécurité, accès aux données, tests, plateforme) et `adding-a-request` |
| `foundation-vue` | Front Vue 3 | Skill `vue-standards` (composants, services Bones.UI, null et undefined, tests) |

### Ce que font les hooks

- **Conventions** (`PostToolUse`, `Stop`) : après chaque édition, les lignes ajoutées sont contrôlées par les packs activés (`dotnet`, `vue`, `vue-app`, `vue-lib`) et par les checks propres au dépôt. Une violation est renvoyée à l'agent avec la règle qui la justifie.
- **Garde git** (`PreToolUse` sur Bash) : refuse force push, push sur une branche protégée, merge, tag, approbation de PR et publication de paquet. Revue, merge et publication restent humains.
- **Tests d'acceptation figés** (`PreToolUse` sur les éditions) : seul l'agent `acceptance-test-writer` écrit dans `tests/acceptance/`. En CI, `guard_acceptance.py --base` refuse une branche qui modifie à la fois ces tests et le code de production.

Les hooks demandent Python 3.11 ou plus. Sans Python, ils ne font rien.

## Installer le kit dans un dépôt

1. Ajouter dans `.claude/settings.json` du dépôt, épinglé sur un tag :

   ```json
   {
     "extraKnownMarketplaces": {
       "dative-foundation": {
         "source": { "source": "github", "repo": "Dative-GPI/foundation-agent-kit", "ref": "v0.1.0" }
       }
     },
     "enabledPlugins": {
       "foundation-workflow@dative-foundation": true,
       "foundation-dotnet@dative-foundation": true,
       "foundation-vue@dative-foundation": true
     }
   }
   ```

   Chaque développeur accepte la confiance du dossier, puis installe les plugins une fois : `claude plugin install foundation-workflow@dative-foundation --scope project` (idem pour les deux autres). Voir [plugins par dépôt](https://code.claude.com/docs/en/plugins/org#require-plugins-per-repository).

2. Lancer `/foundation-workflow:setting-up-repo` : il crée `CLAUDE.md`, `.claude/foundation.toml` et, si besoin, `.claude/checks.py` à partir des [modèles](plugins/foundation-workflow/templates/) et des commandes réelles de la CI du dépôt.

3. Ajouter à la CI du dépôt, après un clone du kit au même tag :

   ```bash
   python3 foundation-agent-kit/plugins/foundation-workflow/scripts/conventions.py --base origin/<base>
   python3 foundation-agent-kit/plugins/foundation-workflow/scripts/guard_acceptance.py --base origin/<base>
   ```

### Ce qui reste dans le dépôt

| Fichier | Rôle |
|---|---|
| `CLAUDE.md` | Carte du dépôt, commandes, pièges. Un plugin ne peut pas en fournir. |
| `.claude/rules/*.md` | Règles propres au domaine, ciblées par `paths:`. |
| `.claude/foundation.toml` | Branche de base, packs de conventions, étapes de vérification, chemins des tests d'acceptation. Format décrit dans [docs/foundation-toml.md](docs/foundation-toml.md). |
| `.claude/checks.py` | Checks de conventions propres au dépôt. |
| `.claude/settings.json` | Plugins activés et permissions propres au dépôt. |

## Le workflow en bref

1. Une spec figée dans `docs/specs/`.
2. Les tests d'acceptation, écrits avant le code par un agent séparé en contexte neuf, relus par un humain, puis figés.
3. L'implémentation, qui fait passer ces tests sans les modifier.
4. La vérification déterministe (`verify.py`), comme la CI.
5. La relecture par un agent qui n'a pas écrit le code.
6. La PR, relue et mergée par un humain ; le rapport de la CI fait foi.

Le détail est dans le skill [`development-workflow`](plugins/foundation-workflow/skills/development-workflow/SKILL.md).

## Versions

Le kit suit semver. Le format de `.claude/foundation.toml`, les noms et options des scripts et leurs codes de sortie sont un contrat ([docs/foundation-toml.md](docs/foundation-toml.md)) : les casser, ou retirer un skill, est une version majeure. Chaque dépôt monte de tag dans sa propre PR, vérifiée par sa CI, quand il en a besoin. Voir [CHANGELOG.md](CHANGELOG.md).

## Contribuer

- `python3 -m unittest discover -s tests` : tests des scripts.
- `claude plugin validate .` : manifeste de la marketplace et des plugins.
- Un nouveau check de convention se calibre avant d'entrer dans un pack : `conventions.py --all <fichiers conformes>` ne doit rien signaler sur du code existant conforme, et il arrive avec son test.
- Les skills restent courts ; le détail va dans `references/`, chargé à la demande.

## Sources

- Claude Code : [composants d'un plugin](https://code.claude.com/docs/en/plugins/components), [marketplaces](https://code.claude.com/docs/en/plugin-marketplaces), [plugins par organisation et par dépôt](https://code.claude.com/docs/en/plugins/org), [hooks](https://code.claude.com/docs/en/hooks).
