---
name: dotnet-standards
description: Standards back-end .NET d'une application ou extension Foundation - architecture API/Kernel/Context, requêtes et pipelines Bones.Flow enregistrés explicitement, sécurité par construction (permissions, organisation, refus par défaut), accès aux données, tests au niveau service avec PostgreSQL réel, plateforme .NET 10. À lire avant d'écrire ou de relire du C# dans un dépôt Foundation.
---

# Standards .NET Foundation

Ces règles valent pour DAT'Foundation, les bibliothèques (Bones) et les extensions créées depuis le modèle `Foundation.Extension.Template`. Le `CLAUDE.md` du dépôt et ses `.claude/rules/` précisent les noms de projets et les exceptions.

## Les cinq règles qui comptent le plus

1. **Rien de magique.** Chaque handler est enregistré à la main dans l'injecteur de son entité, avec un pipeline Bones.Flow explicite. Pas de scan d'assembly, pas d'enregistrement par convention, pas d'attribut qui ajoute un comportement caché. Les conventions sont vérifiées par des tests de structure, pas imposées par de la réflexion.
2. **Refus par défaut.** Chaque requête passe par le middleware de permissions et déclare ses autorisations. Une ressource chargée par identifiant est vérifiée contre l'organisation du contexte. Le détail est dans [references/security.md](references/security.md).
3. **API plate et standard.** Routes centrées sur l'entité, CRUD standard (Get, GetMany, Create, Update en POST, Remove), un lien N-N est une entité de jointure. Le contrôleur ne fait que lier le HTTP et appeler le service.
4. **Une transaction par requête.** Le UnitOfWork valide en fin de pipeline ; un handler n'appelle jamais `SaveChanges`.
5. **Tests au niveau service, sur une vraie base.** Le niveau principal est le Kernel avec sa vraie injection de dépendances et PostgreSQL (Testcontainers). Détail dans [references/tests.md](references/tests.md).

## Références

- [references/architecture.md](references/architecture.md) : projets, couches, chemin d'une requête, injecteurs, Providers.
- [references/api.md](references/api.md) : routes plates et CRUD standard, contrôleur, service, règles des pipelines Bones.Flow, requêtes.
- [references/security.md](references/security.md) : permissions, organisation, Gateway, données sensibles, contrôles de conformité.
- [references/data-access.md](references/data-access.md) : EF Core, UnitOfWork, migrations, requêtes.
- [references/tests.md](references/tests.md) : niveaux, PostgreSQL réel, surcharges permises, tests de structure.
- [references/platform.md](references/platform.md) : .NET 10, paquets, style C#, dépendances.

Pour ajouter une commande ou une requête de bout en bout : `/foundation-dotnet:adding-a-request`.
