# Services et domaine

## Couches

Domaine (modèles, outils purs) ← services (ServiceFactory, composables) ← composants. Un domaine n'importe aucun service ni composant ; un service n'importe rien d'un paquet de composants. Ce qui est partagé entre services et composants vit dans le domaine.

## Modèles

- Par entité : `<Entité>InfosDTO` / `<Entité>Infos` (liste), `<Entité>DetailsDTO` / `<Entité>Details extends <Entité>Infos` (détail), `<Entité>Filters` (au pluriel), `Create<Entité>DTO`, `Update<Entité>DTO`.
- Le constructeur `constructor(params: <Entité>DTO)` copie chaque champ ; les tableaux sont copiés, les sous-objets construits avec leur classe ; une date ISO devient un epoch, protégée si elle est nullable (`params.x ? isoToEpoch(params.x) : null`).
- Un champ optionnel côté API se type `T | null` et le constructeur ne suppose jamais sa présence.

## Services

- Une `ServiceFactory` par entité (`createComplete` ou `create(factory => factory.build(…))`) ; un appel non standard passe par `addCustom`.
- Composables exportés : `use<Entité>` (`get`), `use<Entités>` (`getMany`), `useCreate<Entité>`, `useUpdate<Entité>`, `useRemove<Entité>`, `useSubscribeTo<Entités>`.
- URLs par des fonctions (`ENTITIES_URL()`, `ENTITY_URL(id)`) construites sur l'URL de base du module ; jamais de chaîne brute ailleurs. Tout paramètre placé dans un chemin passe par `encodeURIComponent`.

## Sémantique Bones.UI (1.1 et plus)

- Une instance de `get`/`getMany` annule son appel précédent : seul le dernier met à jour `entity`/`entities`. Deux chargements simultanés demandent deux instances.
- `getMany(filtre)` ne prend que ses arguments : jamais de fonction de filtre en dernier argument, le filtrage est fait par l'API.
- `update` renvoie une `Ref` : lire `.value`.
- Un composable qui en enveloppe un autre renvoie la même forme (mêmes noms, mêmes types).
