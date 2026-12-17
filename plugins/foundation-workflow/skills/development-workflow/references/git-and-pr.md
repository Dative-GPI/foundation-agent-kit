# Git et pull requests

## Branches

- `features/<sujet>` ou `fixes/<sujet>`, créées depuis la branche de base du dépôt (`[repo] base` dans `.claude/foundation.toml`, souvent `origin/dev` pour une application, `origin/main` pour une bibliothèque).
- Une PR vise cette branche de base. Jamais de push direct dessus, jamais de réécriture d'une branche partagée.

## Commits

`type(portée): résumé`, avec `type` parmi `feat`, `fix`, `refactor`, `test`, `docs`, `chore`, `ci`, `perf`. La portée est le module, le composant ou le paquet touché : `fix(DeviceOrganisations): …`, `feat(FSDataTable): …`, `chore(deps): …`. Le résumé dit ce qui change pour l'utilisateur ou le développeur, pas comment.

Les tests d'acceptation d'une spec ont leur propre commit (`test(<spec>): tests d'acceptation`), avant ceux de l'implémentation.

## Une PR, un sujet

Une montée de dépendance, un renommage massif et une évolution fonctionnelle vont dans trois PR. Une PR qu'on ne peut pas relire en une demi-heure se découpe.

## Contenu de la description

1. **Quoi et pourquoi**, en deux ou trois phrases, avec le lien vers la spec ou le ticket.
2. **Critères d'acceptation** : chacun avec le test qui le prouve.
3. **Rapport de vérification** : la sortie de `verify.py --report`, et la liste des étapes sautées avec la raison.
4. **Impact consommateurs** (bibliothèque, API publique, Foundation.Clients, contrat d'API) : ce qui change, les usages trouvés chez les consommateurs, la migration à faire. « Aucun » s'il n'y en a pas, après avoir cherché.
5. **Ce qui n'est pas prouvé** : comportement non couvert, rendu visuel, performance, migration de données à tester sur une copie.

## API publique et versions

- Bibliothèques (Bones, foundation-shared-ui, Foundation.Clients) : semver strict. Retirer ou renommer une prop, un event, un export, une route ou un champ de DTO est un changement majeur, sauf migration fournie et période de dépréciation.
- Avant de resserrer une API publique, chercher ses usages réels chez les consommateurs ; l'usage décide (une prop qu'un consommateur laisse vide pendant un chargement devient optionnelle, elle ne se resserre pas).
- Un changement visible par un consommateur s'ajoute aux notes de version du dépôt, sous « Next version ».
