# Plateforme et style C#

## .NET et paquets

- Les applications ciblent `net10.0` seul. Une bibliothèque peut ajouter `netstandard2.x` si elle a des consommateurs qui l'exigent.
- Versions centralisées dans `Directory.Packages.props` ; aucun `Version` dans un `PackageReference`.
- Paquets Microsoft (ASP.NET Core, EF Core, Npgsql, Extensions) alignés sur la même version majeure que le framework. Pas de préversion en production.
- Bones et Foundation.Clients suivent semver : une montée de version majeure se lit dans le changelog et se fait dans sa propre PR.
- Akka : suivre les conventions de la dernière version de Bones.Akka.
- Pas de nouvelle dépendance large (mapping, médiation, ORM additionnel) sans décision écrite : Bones.Flow et du code écrit à la main couvrent ces besoins, et une dépendance de ce type peut changer de licence.

## Style

```csharp
var devices = await _deviceRepository.GetMany(new DevicesFilter()
{
    OrganisationId = context.OrganisationId,
    Search = filter.Search
});

var result = devices
    .Where(d => d.Enabled)
    .Select(d => d.Id);

return result;
```

- Jamais `return await x;` : `var result = await x;` puis `return result;` (point d'arrêt sur la valeur rendue). Jamais `(await x).Method()` : une ligne pour l'`await`, une pour la transformation.
- Jamais d'`await` d'appel en base dans une boucle : charger d'abord par un filtre large (liste d'identifiants), puis traiter en mémoire.
- Correspondance en mémoire par clé : `Join` / `GroupJoin`, jamais `.Where(x => ids.Contains(x.Key))` (dans une requête EF, `Contains` devient un `IN` et reste correct).
- LINQ : un opérateur par ligne. `IEnumerable<T>` par défaut ; `List<T>` seulement pour muter ou indexer ; pas de `.ToList()` sans raison technique.
- Un filtre passé en argument : `new XxxFilter()` en fin de ligne, accolades sur leurs lignes, une propriété par ligne.
- Pas de méthode privée appelée une seule fois : l'inliner et structurer par des commentaires ; une extraction justifiée va dans une classe dédiée. Exception : les handlers d'acteur `OnXxx` branchés dans un `Receive`, qui gardent le bloc des `Receive` lisible comme une table de routage.

- `async`/`await` de bout en bout, `CancellationToken` propagé ; jamais `.Wait()`, `.GetAwaiter().GetResult()` ni `async void`.
- Nullable activé ; pas de `!` pour faire taire l'analyseur sans commentaire qui dit pourquoi la valeur ne peut pas être nulle.
- Les avertissements du compilateur sont des erreurs en CI (`-warnaserror` ou `TreatWarningsAsErrors`). Un `#pragma warning disable` porte sa justification sur la même ligne.
- `IHttpClientFactory` ou client typé, jamais `new HttpClient()`.
- Une classe par fichier, nommée comme le fichier ; noms explicites, pas d'abréviation.
- Exceptions : une exception métier typée par cas, traduite en code HTTP à un seul endroit (middleware d'exceptions). Jamais d'exception avalée par un `catch` vide.
