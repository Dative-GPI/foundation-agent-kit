# API, services et pipelines

## Routes

- Routes plates, centrées sur l'entité : `/api/<module>/v1/{entities}` ; dans le module Core, `/api/core/v1/organisations/{organisationId:Guid}/{entities}`. Jamais de route imbriquée sous une autre entité : on restreint par un filtre (`GET /data-categories?modelId=…`).
- CRUD standard uniquement : Get `GET {entities}/{id:Guid}`, GetMany `GET {entities}` (filtres en `[FromQuery]`), Create `POST {entities}`, Update **`POST {entities}/{id:Guid}`** (c'est ce qu'envoie `addUpdate` côté front), Remove `DELETE {entities}/{id:Guid}`.
- Pas d'opération métier en endpoint (`/associate`, `/merge`, `/sync`, `/link`) : un lien N-N est une entité de jointure avec son GetMany, Create et Remove, et un middleware d'unicité sur Create.
- Pas de préfixe `All`, `Global` ou `Scoped` dans un nom de type ou de route : le nom de l'entité suffit, le contexte vient des filtres.

## Contrôleur

Il hérite du contrôleur de base de l'application, lie le HTTP, appelle le service et renvoie `Ok(result)`. L'identité (utilisateur, application, langue) se lit par les helpers du contrôleur de base ou le fournisseur de contexte, jamais dans `Request.Headers`.

## Service

- Lecture : appelle le pipeline de la query.
- Mutation : appelle le pipeline de la command, puis recharge l'entité (par le repository, ou par le Provider pour un type `Complete*`) et la convertit en ViewModel dans la langue de la requête.
- Jamais un handler et un Provider pour la même lecture.

## Pipelines Bones.Flow

- Ordre : `.With<PermissionsMiddleware>()` → contrôle d'appartenance de la ressource (`.Add<Licit{Entité}Middleware>()`) → handler (`.Add<…Handler>()`).
- `.With<>` est une garde : elle ne renvoie rien. Un maillon qui renvoie un résultat est en `.Add<>`. Le handler terminal n'appelle jamais `next()`.
- Une garde refuse en **levant une exception** : sans `next()` et sans exception, le pipeline renvoie `default(TResult)` sans erreur.
- Une mutation est injectée en `ICommandHandler` (commit en fin de pipeline) ; un `IQueryHandler` ne commit jamais.
- Un seul pipeline par couple `<TRequest, TResult>` et par module.
- `OnSuccess` / `OnResult` s'exécutent après le commit : un effet externe (IoT Hub, SignalR, mail) y est idempotent et gère ses erreurs.
- Jamais d'entité préchargée par un middleware et passée au handler par la requête : le handler refait son `Get`.
- Aucun secret (mot de passe, jeton) dans une requête : une requête en erreur est journalisée en entier.

## Requêtes

- Chaque requête implémente l'interface de son module et expose `Authorizations` (voir [security.md](security.md)). Les codes viennent de `Authorizations.cs` du module et de la fixture de permissions ; on n'en invente pas.
- L'application et l'organisation viennent du fournisseur de contexte, jamais de la requête.
- Une `Update{Entité}Command` porte tous les champs modifiables de l'entité, tous `required`, pas seulement ceux de la fonctionnalité en cours.
