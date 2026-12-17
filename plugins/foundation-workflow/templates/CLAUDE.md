# <Nom du dépôt>

<!-- Modèle du kit Foundation. Garder ce fichier court : il est chargé à chaque session.
     Le workflow, les standards .NET et Vue et les garde-fous viennent des plugins du kit ;
     ce fichier ne décrit que ce qui est propre à ce dépôt. -->

<Une ou deux phrases : ce que fait le dépôt, qui le consomme, ce qu'il consomme (Foundation.Clients, foundation-shared-ui, Bones).>

## Carte

| Projet | Rôle | Peut dépendre de |
|---|---|---|
| `src/app/core/<Ext>.Core.API` | Contrôleurs du module Core, minces | Core.Kernel |
| `src/app/core/<Ext>.Core.Kernel` | Requêtes, handlers, injecteurs, abstractions | Domain, CrossCutting |
| `src/app/admin/<Ext>.Admin.*` | Idem pour le module Admin | — |
| `src/app/gateway/<Ext>.Gateway.*` | Idem pour le Gateway | — |
| `src/context/<Ext>.Context.Kernel` | DbContext, repositories, UnitOfWork | Domain |
| `src/context/<Ext>.Context.Migrations*` | Migrations EF Core | Context.Kernel |
| `src/shared/<Ext>.Domain` | Modèles et contrats partagés | — |
| `src/app/*-UI` | Front Vue 3 (foundation-shared-ui) | — |

## Commandes

- Tout vérifier comme la CI : `/foundation-workflow:verifying-changes` (étapes dans `.claude/foundation.toml`).
- Lancer localement : `<commande docker compose ou dotnet run>`.
- Migration : `<commande>` (jamais d'édition à la main du snapshot).

## Flux de travail

- Base des PR : `<dev|main>`. Branches `features/<sujet>` et `fixes/<sujet>`.
- Specs dans `docs/specs/`, tests d'acceptation dans `tests/acceptance/<spec>/`.

## Pièges

- <Ce qu'un nouveau développeur se fait piéger à faire : configuration locale, service externe simulé, ordre de démarrage, donnée de référence à créer.>
