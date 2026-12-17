# Tests .NET

## Niveau principal : le service, avec sa vraie injection de dépendances

- Le conteneur est construit à partir du `DependencyInjector` du module, comme en production.
- Seules trois choses se surchargent :
  1. le **fournisseur de contexte de requête** (utilisateur, organisation, langue), pour jouer un acteur donné ;
  2. les **dépendances externes non maîtrisées** (IoT Hub, stockage blob, envoi de mails, MQTT, API tierces) ;
  3. l'**horloge**, pour des dates déterministes.
- Le test appelle le service ou le pipeline de la requête, pas le handler isolé, pour que les middlewares (permissions, accès à la ressource, transaction) soient testés aussi.
- Pas de couche HTTP dans ces tests. Un seul test de fumée par module traverse le contrôleur et les en-têtes d'identité.

## Vraie base PostgreSQL

- Testcontainers, un conteneur par assembly de tests, remis à zéro entre les tests (Respawn ou équivalent).
- Pas d'EF InMemory, pas de SQLite, pas de mock de repository ni de `DbContext` : ils masquent les traductions SQL, `EF.Functions`, `jsonb`, les contraintes et les transactions.
- Les données se préparent par des fixtures ou des builders publics du projet de tests, que les tests d'acceptation peuvent utiliser sans connaître l'implémentation.

## Tests unitaires

Seulement là où il y a de la logique : middlewares (permissions, accès à la ressource), évaluateurs, calculs, conversions. Ils n'ont pas de base de données ; un middleware peut y recevoir des doubles de ses dépendances.

## Tests de structure

Voir les contrôles de conformité de [security.md](security.md) : résolution de l'injection de dépendances, permissions dans chaque pipeline, autorisations déclarées, couches.

## Tests d'acceptation

`tests/acceptance/<spec>/`, au niveau service décrit plus haut, écrits avant l'implémentation par l'agent `acceptance-test-writer` et figés ensuite. La section « API » d'une spec décrit donc le contrat du service Kernel (requête, résultat, erreurs), pas seulement la route HTTP.

## Mutation et couverture

Stryker.NET sur le diff (`--since`), affiché d'abord puis bloquant une fois le seuil calibré ; couverture mesurée sur le diff.

## CI

Les tests bloquent la CI : pas de `continueOnError`, pas de liste d'échecs tolérés. Un test rouge se corrige ou se supprime par une décision humaine écrite.
