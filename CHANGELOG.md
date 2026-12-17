# Changelog

## Next version

- Accès ouvert déclaré par `Permissions.AnyMember` ; check `CS-EMPTY-AUTHORIZATIONS` dans le pack `dotnet`.
- `docs/foundation-toml.md` : format de `.claude/foundation.toml` et des scripts, traité comme un contrat versionné.
- Skill `writing-specs`, modèle `templates/spec.md` et `check_spec.py` (structure d'une spec avant les tests d'acceptation).
- Agent `acceptance-verifier` : vérifie, critère par critère, la preuve de chaque critère d'acceptation ; lancé par `reviewing-changes` en parallèle de `change-reviewer`.
- `implementing-changes` : spec `ready` obligatoire, conditions d'arrêt, deux tours de relecture au plus.
- Pack `vue-lib` (pas de bloc `<style>` ni de style littéral dans les composants de bibliothèque).
- Pack `dotnet` : checks `CS-AWAIT-CHAIN`, `CS-CONTAINS-MATCH`, `CS-FORBIDDEN-PREFIX`, `CS-CONTROLLER-HEADERS`, `CS-CUSTOM-ROUTE`, `CS-NESTED-ROUTE`, `CS-DBCONTEXT-INJECTION`.
- `foundation-dotnet` : référence `api.md` (routes plates, CRUD standard, règles de pipeline), compléments architecture, accès aux données et style.
- `foundation-vue` : services uniquement via les composables, documentation des composants partagés, routes d'application.

## 0.1.0

Première version.

- `foundation-workflow` : workflow spec → tests d'acceptation → implémentation → vérification → relecture → PR ; agents `acceptance-test-writer` et `change-reviewer` ; moteur de conventions avec packs `dotnet`, `vue`, `vue-app` et checks propres au dépôt ; `verify.py` piloté par `.claude/foundation.toml` ; gardes git et tests d'acceptation figés ; modèles de configuration.
- `foundation-dotnet` : standards architecture, sécurité, accès aux données, tests et plateforme ; skill `adding-a-request`.
- `foundation-vue` : standards composants, services Bones.UI, null et undefined, tests.
