# Sécurité par construction

Le principe : une requête est refusée tant qu'elle n'a pas prouvé qu'elle est permise, et cette preuve est écrite dans le code, au même endroit pour toutes les requêtes. Une convention de sécurité qui n'est vérifiée que par la relecture finit par être oubliée : chacune a son test de conformité.

## Permissions

- Toute requête déclare ses `Authorizations`, et tout pipeline commence par le middleware de permissions du module.
- Une liste d'autorisations vide ne veut jamais dire « ouvert à tous » : elle est refusée par le test de conformité. Une requête accessible à tout membre de l'organisation le déclare par une valeur explicite, `Authorizations => new[] { Permissions.AnyMember };`, jamais par une interface marqueur ni par une liste vide. Ce choix se justifie dans la PR.
- Le code d'autorisation est une constante de `Authorizations.cs` du Kernel, déclarée aussi dans les fixtures de permissions de l'application. Jamais de chaîne écrite en dur dans une requête.

## Organisation (tenant)

- Dans le module Core, toute route est sous `organisations/{organisationId}` et l'organisation vient du contexte de requête, initialisé et vérifié (appartenance de l'acteur) par le middleware d'entrée, une seule fois. Pas de second middleware de pipeline qui revérifie la présence de l'organisation : le contexte la garantit. Un handler ne lit jamais l'organisation dans le corps ou les filtres d'une requête.
- Une ressource chargée ou modifiée par son identifiant est vérifiée contre l'organisation du contexte **avant** toute lecture de son contenu ou écriture. Un identifiant d'une autre organisation donne le même résultat qu'un identifiant inexistant (pas d'information sur son existence).
- Une liste est toujours filtrée par l'organisation du contexte, dans la requête en base, pas après chargement.

## Gateway et accès anonyme

- Les routes exigent l'authentification par défaut (`RequireAuthorization()` sur les contrôleurs). `[AllowAnonymous]` est une exception rare, commentée et justifiée dans la PR.
- Les en-têtes d'identité transmis par la plateforme ne sont lus qu'à un seul endroit (le fournisseur de contexte de requête), jamais dans un contrôleur ou un handler.

## Données et secrets

- Aucun secret, jeton ou chaîne de connexion dans le code ou dans un `appsettings.json` commité : variables d'environnement ou coffre de secrets.
- Pas de SQL construit par concaténation ou interpolation dans une méthode `Raw` : LINQ, `FromSql`/`ExecuteSql` paramétrés.
- Les logs ne contiennent ni jeton, ni mot de passe, ni donnée personnelle (adresse mail, nom, position) : un identifiant suffit.
- Une entrée utilisateur est validée à la frontière (taille, format, énumérations) avant d'atteindre le handler.
- Un message d'erreur renvoyé au client ne contient ni pile d'appels, ni requête SQL, ni détail d'infrastructure.

## Contrôles de conformité (tests de structure)

À maintenir dans le projet de tests de chaque application :

1. **Résolution de l'injection de dépendances** : construire le conteneur depuis le `DependencyInjector` de chaque module et résoudre chaque handler enregistré. Une dépendance oubliée échoue en CI, pas en production.
2. **Permissions** : chaque `IQueryHandler`/`ICommandHandler` résolu est un pipeline dont le premier middleware est celui des permissions.
3. **Autorisations déclarées** : chaque type de requête a une liste d'autorisations non vide ; l'accès ouvert s'y écrit `Permissions.AnyMember`, et ce test liste les requêtes qui l'utilisent pour que la revue les voie.
4. **Couches** : aucune référence d'un Kernel vers un projet API, ni de Domain vers un Kernel.

Ajouter une exception à l'un de ces tests est une décision humaine, écrite dans la PR.
