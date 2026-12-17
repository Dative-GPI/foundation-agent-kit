# Architecture d'une application Foundation

## Projets et sens des dépendances

Une application (la plateforme ou une extension) se découpe par module, Core, Admin et Gateway, chacun en deux projets, plus un contexte de données et des projets partagés :

| Projet | Contient | Dépend de |
|---|---|---|
| `*.API` | `Program.cs`, contrôleurs, middlewares HTTP | son Kernel |
| `*.Kernel` | Requêtes, handlers, middlewares de pipeline (permissions, appartenance, unicité), injecteurs, services, ViewModels, `Authorizations.cs` | Domain, CrossCutting |
| `Context.Kernel` | `DbContext`, DTOs EF, implémentations des repositories, UnitOfWork | Domain |
| `Context.Migrations*` | Migrations EF Core et fixtures de données de référence | Context.Kernel |
| `Domain` | Modèles (`*Infos`, `*Details`), filtres, commandes de repository, interfaces de repositories | rien de l'application |
| `CrossCutting` | Providers (assemblage de plusieurs repositories) et outils transverses | Domain |

Les dépendances ne remontent jamais : un Kernel ne référence pas un projet API, Domain ne référence aucun Kernel, un module ne référence pas le Kernel d'un autre module. Un test de structure (ArchUnitNET ou équivalent) le vérifie.

## Le chemin d'une requête

```
Contrôleur  →  Service  →  Pipeline Bones.Flow  →  Handler  →  Repositories / Providers
(ViewModel)    (requête)   (middlewares)           (logique)    (abstractions du Kernel)
```

- **Contrôleur** : route, liaison du ViewModel, appel du service, code HTTP. Rien d'autre.
- **Service** : construit la requête (`*Query`, `*Command`) à partir du ViewModel et du contexte, exécute le pipeline, convertit le résultat en ViewModel.
- **Requête** : un objet par cas d'usage, `IRequest<TResult>` ou `IRequest`, qui implémente l'interface de son module (`ICoreRequest`, `IAdminRequest`…) et déclare ses `Authorizations`.
- **Pipeline** : construit dans l'injecteur de l'entité, dans l'ordre permissions, contrôle d'appartenance de la ressource, handler. Règles détaillées dans [api.md](api.md).
- **Handler** : `IQueryHandler<TRequest, TResult>` ou `ICommandHandler<TRequest>`, une seule responsabilité, aucune connaissance de HTTP.

## Injecteurs

Un injecteur par entité (`DI/Injectors/<Entité>Injector.cs`) enregistre ses handlers et leurs pipelines :

```csharp
public static IServiceCollection AddDevices(this IServiceCollection services)
{
    services.AddScoped<DevicesQueryHandler>();
    services.AddScoped<IQueryHandler<DevicesQuery, IEnumerable<DeviceInfos>>>(sp =>
        sp.GetPipelineFactory<DevicesQuery, IEnumerable<DeviceInfos>>()
            .With<PermissionsMiddleware>()
            .Add<LicitDevicesMiddleware>()
            .Add<DevicesQueryHandler>()
            .Build());

    return services;
}
```

L'injecteur du module (`DependencyInjector`) appelle chaque injecteur d'entité. C'est aussi lui que les tests d'intégration appellent pour construire la vraie injection de dépendances.

## Ce qu'on ne fait pas

- Appeler un handler directement (sans son pipeline), ou un repository depuis un contrôleur.
- Enregistrer des handlers par scan d'assembly ou par attribut.
- Mettre de la logique dans un ViewModel, un mapping ou un contrôleur.
- Partager un `DbContext` entre requêtes ou le capturer dans un singleton.
- Ajouter un framework de médiation ou une nouvelle bibliothèque de mapping : Bones.Flow et un mapping écrit à la main suffisent.

## Providers

Une entité enrichie par plusieurs domaines a un Provider (`CrossCutting/Services/Providers/`) : `Get(id)` → `Complete{Entité}Details`, `GetMany(filter)` → `Complete{Entité}Infos`, `Filter(completeFilter)` → `{Entité}Infos`.

- Chaque repository est interrogé séparément, sans jointure SQL entre domaines ; l'assemblage se fait en mémoire avec `Join` / `GroupJoin`.
- Jamais de mutation d'un objet renvoyé par un repository : construire un nouvel objet (`with { }` sur un record).
- Un filtre sur une navigation collection est d'abord résolu en identifiants (repository de la table de jointure) ; le repository reçoit un filtre entièrement résolu.
- Le query handler d'un type `Complete*` appelle le Provider, pas le repository.
