# Composants

## Forme

- `defineComponent({ name: "XxxYyy", components: { … }, props: { … }, emits: [ … ], setup(props, { emit }) { … } })` ; jamais de `<script setup>`. `name` est égal au nom du fichier.
- Ordre dans `setup()` : 1. composables, 2. `ref`, 3. `computed`, 4. méthodes et handlers, 5. `watch` (toujours en dernier), 6. `return` à plat, constantes utilisées par le template comprises (`ColorEnum`…).
- `ref()` uniquement, jamais `reactive()`. Toute valeur dérivée passe par `computed()`, jamais par une expression calculée dans le template (`:width="props.width || 'hug'"`, `index + 1`) : le template lie des noms. Le type de retour d'un `computed` ne s'annote que si l'inférence l'élargit.
- Un `ref` de composant se type `ref<InstanceType<typeof FSXxx> | null>(null)`.
- Un composable s'écrit `export const useXxx = (…) => { … };`. Ses paramètres sont typés (jamais `Ref<any>`) et il ne renvoie que ce qu'il produit.
- Premier chargement : `watch(source, handler, { immediate: true })`, pas `onMounted` suivi du même appel dans un `watch`.
- Égalité stricte (`===`, `!==`), sauf `== null` / `!= null` pour « null ou undefined ». Chaînes et imports entre guillemets doubles. `const`, ou `let` si réaffecté ; jamais `var`.
- Pas d'état global par Pinia ou Vuex : un état partagé vit dans des `ref` de module exposées par un composable.

## Props

- Dans le template, une prop se lit `props.x`, `setup` renvoyant `props` (`return { props, … }`) ; jamais `x` ni `$props.x`. Une variable de slot ne s'appelle jamais `props` (`#activator="{ props: activatorProps }"`).
- Chaque prop déclare `type`, `required` et, si elle est optionnelle, `default` : `null` pour l'absence de valeur, une fonction pour un objet ou un tableau. Une prop dont le défaut est `null` l'admet dans son type (`Object as PropType<GroupFilters | null>` ; pour une fonction `[Function, null] as PropType<((id: string) => string) | null>`). Une prop requise n'a pas de `default`.
- Une prop qui reçoit une couleur se type `ColorBase` (`string | ColorEnum`), pas `ColorEnum` seul : une entité porte souvent une couleur hors énumération.

## Events et attributs

- Nom d'un event : `update:x`, un verbe (`click`, `submit`, `remove`) ou `verbe:objet` en camelCase (`click:submitButton`).
- **Tout event émis ou relayé est déclaré dans `emits`.** Sinon le listener du parent reste dans `$attrs`, part vers l'enfant et le handler s'exécute deux fois. Un event déclaré sort de `$attrs` : le relayer explicitement s'il doit atteindre un enfant.
- Un champ vidé émet `null`, et son type le dit (`string | null`). Un composant qui l'enveloppe propage l'absence de valeur ; jamais de `?? 0` qui la remplace.
- Relayer `$attrs` à un autre élément que la racine impose `inheritAttrs: false`.

## Affichage

- Mise en page avec `FSRow` / `FSCol` ; un `<div>` seulement pour un élément qui n'est pas une mise en page en flex (positionné, cellule de grille CSS).
- Couleurs par `ColorEnum` ou une `ColorBase` reçue, jamais une chaîne littérale dans notre code.
- Textes : `$tr("cle.en-kebab-case", "Fallback anglais", …paramètres)`, toujours avec le fallback.
- Pas de `style="…"` littéral pour ce qu'une classe ou une prop d'un `FS*` sait faire ; `:style` seulement pour une valeur calculée.
- Avant d'écrire ou d'utiliser un composant, lire la fiche du composant `FS*` (props, events, slots, exemples) dans le catalogue Storybook de foundation-shared-ui ou son serveur MCP de documentation quand il tourne. Ne jamais utiliser une prop, un event ou un slot absent de la fiche. Envelopper Vuetify directement (`<v-…>`) n'est permis que dans la bibliothèque, dont c'est le rôle.

## Dans foundation-shared-ui seulement

- Aucun bloc `<style>` dans un composant : le SCSS vit dans `styles/`, avec des classes `fs-*`.
- Les composants de la bibliothèque s'importent explicitement entre eux, par leur chemin de paquet, et se déclarent dans `components`.
- Un composant exporté a le préfixe `FS` et un nom de fichier unique dans tout le dépôt (l'auto-import des consommateurs indexe par nom de fichier).
- Toute modification d'API publique (prop, event, slot, export, signature de composable) est listée dans « Impact consommateurs » de la PR et dans les notes de version.

## Dans une application seulement

- Les composants `FS*` et Vuetify sont importés automatiquement par le loader de foundation-shared-ui : ne pas les importer à la main.
- Les routes de l'application sont scopées `/organisations/:organisationId/…`.
- Un sous-objet d'agrégat (graphique, tableau de bord) porte une clé stable générée côté client (`hiddenCode`, `uuidv4()`) : ne jamais faire correspondre sur son `id`, qui change à chaque sauvegarde.
- Un composant de l'application qui serait utile à d'autres applications se propose à foundation-shared-ui plutôt que de se copier.

## Nommage

- Une copie locale modifiable avant émission s'appelle `actualX` ; une valeur calculée se nomme par ce qu'elle contient (`visibleHeaders`, `filteredItems`). Jamais `innerX`.
- Un commentaire dit ce que fait le code et pourquoi, jamais son histoire.
