# Changelog

## Next version

- Accès ouvert déclaré par `Permissions.AnyMember` ; check `CS-EMPTY-AUTHORIZATIONS` dans le pack `dotnet`.
- `docs/foundation-toml.md` : format de `.claude/foundation.toml` et des scripts, traité comme un contrat versionné.

## 0.1.0

Première version.

- `foundation-workflow` : workflow spec → tests d'acceptation → implémentation → vérification → relecture → PR ; agents `acceptance-test-writer` et `change-reviewer` ; moteur de conventions avec packs `dotnet`, `vue`, `vue-app` et checks propres au dépôt ; `verify.py` piloté par `.claude/foundation.toml` ; gardes git et tests d'acceptation figés ; modèles de configuration.
- `foundation-dotnet` : standards architecture, sécurité, accès aux données, tests et plateforme ; skill `adding-a-request`.
- `foundation-vue` : standards composants, services Bones.UI, null et undefined, tests.
