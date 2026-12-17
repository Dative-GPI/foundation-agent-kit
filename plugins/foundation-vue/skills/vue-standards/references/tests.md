# Tests front

- **Unitaires** (Vitest) : fonctions pures, constructeurs DTO → modèle, composables. Dans une bibliothèque publiée en sources, les tests vivent hors des paquets publiés (dossier `tests/`).
- **Stories comme tests** (Storybook + Vitest en navigateur) : chaque story est un test de rendu qui échoue au moindre avertissement de Vue ; sa fonction `play` en fait un test d'interaction. Lancer le navigateur dans l'image Docker du dépôt, pas sur l'hôte.
- Un comportement se prouve par une `play` avec assertions (`expect(args.onClick).toHaveBeenCalledTimes(1)`), pas par un rendu seul.
- Un composant connecté obtient ses données par une API mockée (adaptateur de mock axios du dépôt), avec des mocks conformes aux DTO ; jamais d'appel réseau réel, jamais de données en dur pour contourner le service.
- On teste l'interface publique (props, events, slots, rendu), jamais l'état interne.
- Un bug corrigé arrive avec le test qui échoue sans la correction.
- Interdit pour obtenir un vert : supprimer ou désactiver un test ou une story, affaiblir une assertion, neutraliser `console.warn`, passer l'accessibilité d'une story à `off`.
