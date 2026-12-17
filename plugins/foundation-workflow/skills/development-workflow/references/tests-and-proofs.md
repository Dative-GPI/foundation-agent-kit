# Tests et preuves

## Principe : la preuve ne vient pas de celui qui livre

L'agent qui implémente n'écrit pas les tests qui jugent son travail et ne produit pas le rapport qui fait foi. Trois mécanismes séparent la preuve de la livraison :

1. **Tests d'acceptation écrits avant, par un autre.** Un rédacteur en contexte neuf (même modèle, sans l'historique de l'implémentation) traduit les critères de la spec en tests. Un humain les relit avant l'implémentation.
2. **Tests figés.** Une fois relus, ils ne changent plus dans la PR d'implémentation. La CI le vérifie (`guard_acceptance.py --base <base>`) : une branche qui modifie à la fois des tests d'acceptation et du code de production échoue.
3. **Rapport produit par la CI.** Le tableau de `verify.py` aide l'agent et le relecteur ; seul le résultat de la pipeline fait foi au merge.

Un test que l'implémenteur conteste ne se contourne pas : il s'arrête, écrit le désaccord (test, comportement attendu selon lui, extrait de la spec) et un humain tranche, en corrigeant la spec et le test, ou en confirmant le test.

## Où vivent les tests d'acceptation

- `tests/acceptance/<spec>/` par défaut (configurable par `[acceptance] paths`).
- Un test par critère, nommé d'après lui (`AC03_un_membre_sans_permission_recoit_un_refus`).
- Ils n'utilisent que l'interface publique de ce qu'ils testent (service Kernel, API, composant) et des données préparées par des fixtures ou des builders publics, jamais par des détails d'implémentation (table interne, méthode privée, ordre d'appel).

## Niveaux de test

- **Intégration au niveau service, d'abord.** La plupart du code d'une application Foundation est du câblage (requête, pipeline, repository, mapping). Son risque est dans l'assemblage, pas dans la logique : le niveau principal est donc le service avec sa vraie injection de dépendances et une vraie base. Détail .NET : skill `foundation-dotnet:dotnet-standards`.
- **Unitaire là où il y a de la logique** : middlewares, évaluateurs, calculs, conversions, composables, fonctions pures.
- **Fumée** pour la couche de transport (un test qui traverse le contrôleur et les en-têtes) : elle n'est pas répétée pour chaque critère.
- **Structure** : tests d'architecture (dépendances entre couches, conventions de nommage, chaque requête a son pipeline) et test de résolution de l'injection de dépendances. Ils transforment une convention en capteur.

## Ce que doit prouver une PR

- Chaque critère d'acceptation a un test qui échoue sans le changement.
- Un bug corrigé arrive avec le test qui le reproduit.
- Un comportement (event, interaction, effet) se prouve par une assertion sur le résultat, pas par un rendu ou un appel sans vérification.
- On teste l'interface publique, jamais l'état interne.

## Couverture et mutation

- Couverture mesurée sur le diff, pas sur tout le dépôt.
- Test de mutation sur le diff (Stryker.NET, StrykerJS) : affiché d'abord sans bloquer, le temps de calibrer le seuil sur le dépôt, puis bloquant sur les lignes modifiées. Un mutant survivant sur une ligne ajoutée est un test manquant ou une assertion trop faible.

## Interdits pour obtenir un vert

Supprimer, désactiver, ignorer (`[Skip]`, `.skip`, `it.todo`) ou affaiblir un test ; ajouter un test à une liste d'échecs connus ; neutraliser un avertissement de test (`console.warn` muet) ; remplacer une dépendance réelle par un mock pour éviter une erreur. Un test instable se signale, il ne se relance pas jusqu'au vert.
