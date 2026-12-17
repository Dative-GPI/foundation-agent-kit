# `.claude/foundation.toml` : référence

Ce fichier est le contrat entre un dépôt et le kit : les scripts du kit (`verify.py`, `conventions.py`, `guard_acceptance.py`, `guard_git.py`) le lisent, et un outil externe (pipeline, orchestrateur d'agents) peut le lire pour connaître la base et les commandes de vérification d'un dépôt. Les noms de sections et de clés ci-dessous sont stables : en retirer, en renommer ou en changer le sens est une version majeure du kit. En ajouter une, facultative, est une version mineure.

| Clé | Type | Défaut | Sens |
|---|---|---|---|
| `[repo] base` | chaîne | `origin/main` | Référence git de la branche visée par les PR. La base d'un diff est `merge-base(HEAD, base)`. |
| `[repo] protected` | liste | `["main", "master", "dev", "develop"]` | Branches sur lesquelles un agent ne pousse jamais. |
| `[conventions] packs` | liste | `[]` | Packs de conventions du kit : `dotnet`, `vue`, `vue-app` (application qui consomme foundation-shared-ui), `vue-lib` (bibliothèque de composants). Un nom inconnu est une erreur. |
| `[conventions] checks` | chemin | `.claude/checks.py` | Checks propres au dépôt (liste `CHECKS` de `foundation_kit.Check`). Facultatif. |
| `[acceptance] paths` | liste de globs | `["tests/acceptance/**"]` | Tests d'acceptation figés. |
| `[[verify.steps]]` | tableau | `[]` | Étapes de vérification, lancées dans l'ordre. |
| `verify.steps.name` | chaîne | requis | Nom de l'étape, unique ; sert aux logs (`.verify-logs/<name>.log`) et à `--skip`. |
| `verify.steps.run` | chaîne | requis | Commande shell, lancée depuis la racine (ou `cwd`). `{base}` est remplacé par le commit de base. |
| `verify.steps.when` | liste de globs | toutes | L'étape ne tourne que si le diff touche un de ces fichiers. Absent : toujours. |
| `verify.steps.cwd` | chemin | racine | Dossier où lancer la commande. |
| `verify.steps.note` | chaîne | — | Prérequis affiché au lancement (Docker, base de données…). |

Les étapes `conventions` et `acceptance` sont toujours ajoutées en tête par `verify.py` ; un dépôt ne les déclare pas.

Codes de sortie : `verify.py`, `conventions.py --base` et `guard_acceptance.py --base` renvoient 0 si tout est vert, 1 en cas d'échec, 2 si la vérification n'a pas pu tourner (base introuvable, configuration illisible).
