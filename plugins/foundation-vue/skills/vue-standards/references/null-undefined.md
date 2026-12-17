# null et undefined

Le back-end est en C#, où l'absence de valeur s'écrit `null`. La règle suit cette frontière :

- **Ce qui vient du back** (DTO de réponse, modèles construits depuis eux) : `null`. Un champ est typé `x: T | null`, sans `?` : il est toujours présent, éventuellement nul.
- **Props non requises** : `default: null`, et le type admet `null`.
- **Filtres de requête** (`*Filters`) : les propriétés optionnelles sont permises, `x?: T | null`. On n'oblige pas à mettre chaque filtre d'un `getMany` à `null`.
- **Ailleurs** (variables locales, paramètres optionnels, API tierces comme Vuetify ou le navigateur) : `undefined` est permis. Pour passer une valeur nullable à une API qui attend `T | undefined`, `x ?? undefined` à l'appel suffit.
- Pour tester l'absence, `== null` / `!= null` couvre les deux.
