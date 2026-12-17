---
name: adding-a-request
description: Ajoute une requête (query ou command) de bout en bout dans une application ou extension Foundation - requête, handler, pipeline dans l'injecteur, service, contrôleur, ViewModel, autorisation et tests. À utiliser quand on doit créer une route, un cas d'usage ou un CRUD côté back-end.
argument-hint: "<module> <entité> <cas d'usage>"
---

# Ajouter une requête de bout en bout

Entrée : `$ARGUMENTS` (par exemple `Core Device getMany`).

Avant tout : lire `references/architecture.md`, `references/api.md` et `references/security.md` du skill `dotnet-standards`, puis trouver dans le dépôt l'entité la plus proche qui suit déjà ce chemin et s'en servir de modèle (fichier par fichier).

## Fichiers, dans l'ordre

1. **Autorisation** : constante dans `Authorizations.cs` du Kernel, et sa déclaration dans les fixtures de permissions (avec traduction), sauf si la requête réutilise une autorisation existante. Accès ouvert à tout membre : `Authorizations => new[] { Permissions.AnyMember };`, justifié dans la PR, jamais une liste vide.
2. **Requête** : `Requests/Queries/<Entités>/<Entité>sQuery.cs` ou `Requests/Commands/...`, qui implémente l'interface du module et déclare `Authorizations`. Pas d'identifiant d'organisation dans ses propriétés : il vient du contexte.
3. **Handler** : `Handlers/QueryHandlers/...` ou `Handlers/CommandHandlers/...`. Il passe par les abstractions (repositories, providers), filtre par l'organisation du contexte, et ne valide pas de transaction lui-même.
4. **Contrôle d'appartenance** : pour une entité de l'organisation, le `Licit{Entité}Middleware` qui vérifie que la ressource appartient à l'organisation du contexte et lève une exception sinon. Pour une entité de jointure, un `Unique{Entité}Middleware` sur Create.
5. **Injecteur** : enregistrement du handler et de son pipeline (`.With<PermissionsMiddleware>()`, `.Add<Licit…Middleware>()`, `.Add<…Handler>()`, `.Build()`) dans l'injecteur de l'entité, appelé par le `DependencyInjector` du module. Une mutation en `ICommandHandler`, une lecture en `IQueryHandler`.
6. **Repository** (si besoin) : méthode standard dans l'interface de `Domain`, implémentation dans `Context.Kernel`, filtrage en base. Une donnée qui assemble plusieurs domaines passe par un Provider de `CrossCutting`.
7. **Service** : construit la requête depuis le ViewModel, exécute le pipeline ; après une mutation, recharge l'entité (repository ou Provider) et la convertit en ViewModel.
8. **ViewModels et mapping** : ViewModel d'entrée (filtres, création, mise à jour) et de sortie ; mapping écrit à la main ou selon la convention en place dans le dépôt.
9. **Contrôleur** : route plate (`{entities}`, sous `organisations/{organisationId:Guid}/` pour Core), verbes du CRUD standard (Update en `POST {entities}/{id:Guid}`), appel du service, rien d'autre.
10. **Client front** (si l'application a une UI) : DTO, modèle, URL et composables via la `ServiceFactory` de Bones.UI, selon `foundation-vue:vue-standards`.

## Tests

- Les tests d'acceptation de la spec existent déjà (ils ont été écrits avant) : les faire passer sans les modifier.
- Ajouter au minimum, au niveau service : le cas nominal, le refus sans l'autorisation, le refus sur une ressource d'une autre organisation (pour une requête par identifiant), et le cas vide pour une liste.
- Vérifier que les tests de structure (résolution de l'injection de dépendances, permissions dans chaque pipeline) passent.

Puis `/foundation-workflow:verifying-changes`.
