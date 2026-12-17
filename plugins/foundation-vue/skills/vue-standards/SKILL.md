---
name: vue-standards
description: Standards front Vue 3 + TypeScript des dépôts Foundation (foundation-shared-ui, plateforme, extensions) - forme des composants (defineComponent + setup), réactivité, props et events, null et undefined, services et composables Bones.UI, affichage avec les composants FS*, tests et stories. À lire avant d'écrire ou de relire un .vue ou un service front.
---

# Standards Vue Foundation

Ces règles valent pour la bibliothèque foundation-shared-ui et pour les applications qui la consomment (UI de la plateforme et des extensions). Ce qui ne vaut que pour l'une ou l'autre est signalé.

## L'essentiel

1. **Forme unique** : `defineComponent({ name, components, props, emits, setup(props, { emit }) { … } })`. Jamais `<script setup>`. `name` est égal au nom du fichier.
2. **`ref()` seulement**, jamais `reactive()` ; toute valeur dérivée dans un `computed`, jamais calculée dans le template.
3. **Props immuables, events déclarés** : on émet une nouvelle valeur ; tout event émis ou relayé est dans `emits`.
4. **null pour ce qui vient du back** : voir [references/null-undefined.md](references/null-undefined.md).
5. **Données par les services** : un composant n'appelle jamais HTTP ; il passe par les composables d'une `ServiceFactory` Bones.UI.
6. **Affichage par les composants `FS*`** : mise en page `FSRow`/`FSCol`, couleurs par `ColorEnum`, textes par `$tr` avec un fallback anglais.

## Références

- [references/components.md](references/components.md) : forme, ordre dans `setup`, props, events, attributs, affichage, nommage.
- [references/services.md](references/services.md) : domaine, DTO et modèles, ServiceFactory, sémantique Bones.UI.
- [references/null-undefined.md](references/null-undefined.md) : la règle null / undefined.
- [references/tests.md](references/tests.md) : tests unitaires, stories, ce qu'un test doit prouver.

Les conventions détectables automatiquement sont vérifiées par le pack `vue` (et `vue-app` dans une application) du moteur de conventions de `foundation-workflow`.
