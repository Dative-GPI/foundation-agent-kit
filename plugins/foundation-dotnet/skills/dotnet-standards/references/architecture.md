# Architecture d'une application Foundation

## Projets et sens des dépendances

Une application (la plateforme ou une extension) se découpe par module, Core, Admin et Gateway, chacun en deux projets, plus un contexte de données et des projets partagés :

| Projet | Contient | Dépend de |
|---|---|---|
| `*.API` | `Program.cs`, contrôleurs, middlewares HTTP | son Kernel |
| `*.Kernel` | Requêtes, handlers, middlewares de pipeline, injecteurs, services, abstractions (interfaces de repositories et de providers), ViewModels | Domain, CrossCutting |
| `Context.Kernel` | `DbContext`, implémentations des repositories, UnitOfWork | Domain, abstractions des Kernels |
| `Context.Migrations*` | Migrations EF Core et fixtures de données de référence | Context.Kernel |
| `Domain` | Modèles partagés (`*Infos`, `*Details`, filtres, `Create*`/`Update*`) | rien de l'application |
| `CrossCutting` | Outils transverses sans dépendance métier | rien de l'application |

Les dépendances ne remontent jamais : un Kernel ne référence pas un projet API, Domain ne référence aucun Kernel, un module ne référence pas le Kernel d'un autre module. Un test de structure (ArchUnitNET ou équivalent) le vérifie.

## Le chemin d'une requête

```
Contrôleur  →  Service  →  Pipeline Bones.Flow  →  Handler  →  Repositories / Providers
(ViewModel)    (requête)   (middlewares)           (logique)    (abstractions du Kernel)
```

- **Contrôleur** : route, liaison du ViewModel, appel du service, code HTTP. Rien d'autre.
- **Service** : construit la requête (`*Query`, `*Command`) à partir du ViewModel et du contexte, exécute le pipeline, convertit le résultat en ViewModel.
- **Requête** : un objet par cas d'usage, `IRequest<TResult>` ou `IRequest`, qui implémente l'interface de son module (`ICoreRequest`, `IAdminRequest`…) et déclare ses `Authorizations`.
- **Pipeline** : construit dans l'injecteur de l'entité. Les middlewares (`With<…>()`) s'exécutent avant le handler (`Add<…>()`) dans l'ordre écrit : permissions d'abord, puis contrôles d'accès à la ressource, puis le handler.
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
- Ajouter une bibliothèque de mapping ou un framework de médiation : Bones.Flow et un mapping écrit à la main suffisent.
