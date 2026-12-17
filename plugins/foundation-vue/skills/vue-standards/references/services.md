# Services et domaine

## Couches

Domaine (modèles, outils purs) ← services (ServiceFactory, composables) ← composants. Un domaine n'importe aucun service ni composant ; un service n'importe rien d'un paquet de composants. Ce qui est partagé entre services et composants vit dans le domaine.

## Modèles

- Par entité : `<Entité>InfosDTO` / `<Entité>Infos` (liste), `<Entité>DetailsDTO` / `<Entité>Details extends <Entité>Infos` (détail), `<Entité>Filters` (au pluriel), `Create<Entité>DTO`, `Update<Entité>DTO`.
- Le constructeur `constructor(params: <Entité>DTO)` copie chaque champ ; les tableaux sont copiés, les sous-objets construits avec leur classe ; une date ISO devient un epoch, protégée si elle est nullable (`params.x ? isoToEpoch(params.x) : null`).
- Un champ optionnel côté API se type `T | null` et le constructeur ne suppose jamais sa présence.

## Services

- Une `ServiceFactory` par entité (`createComplete` ou `create(factory => factory.build(…))`) ; un appel non standard passe par `addCustom`.
- **Un service ne s'utilise jamais directement, seulement par ses composables.** La ServiceFactory reste privée dans son fichier, qui n'exporte que des composables, jamais le service ni une de ses méthodes (`export const getX = XServiceFactory.getMany`). Un composable qui a besoin de données reçoit ce que rend un composable (`getMany`, `fetching`, le `fetch` d'un `ComposableFactory.custom`), jamais une ServiceFactory.
- Composables exportés : `use<Entité>` (`get`), `use<Entités>` (`getMany`), `useCreate<Entité>`, `useUpdate<Entité>`, `useRemove<Entité>`, `useSubscribeTo<Entités>`, et `use<Entités>Count` quand l'API compte (`ComposableFactory.custom` sur `countMany`, mêmes filtres que `getMany`).
- `addUpdate` envoie un **POST** sur `ENTITY_URL(id)`, comme l'API.
- Un en-tête HTTP ne s'ajoute jamais dans un composant : ce sont les plugins de l'application qui les posent.
- URLs par des fonctions (`ENTITIES_URL()`, `ENTITY_URL(id)`) construites sur l'URL de base du module ; jamais de chaîne brute ailleurs. Tout paramètre placé dans un chemin passe par `encodeURIComponent`.

## Sémantique Bones.UI (1.1 et plus)

- Une instance de `get`/`getMany` annule son appel précédent : seul le dernier met à jour `entity`/`entities`. Deux chargements simultanés demandent deux instances.
- `getMany(filtre)` ne prend que ses arguments : jamais de fonction de filtre en dernier argument, le filtrage est fait par l'API.
- `update` renvoie une `Ref` : lire `.value`.
- Un composable qui en enveloppe un autre renvoie la même forme (mêmes noms, mêmes types).
- Un `watch` sur des filtres compare l'ancienne et la nouvelle valeur (`_.isEqual`) avant de relancer un `getMany`.
