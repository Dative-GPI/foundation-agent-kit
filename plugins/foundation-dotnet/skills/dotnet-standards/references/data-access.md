# Accès aux données

- **UnitOfWork.** Une requête = une transaction, validée par le UnitOfWork en fin de pipeline. Un handler ou un repository n'appelle jamais `SaveChanges`.
- **Repositories.** L'interface vit dans `Domain`, l'implémentation dans `Context.Kernel`. Un repository renvoie des modèles du domaine, jamais un DTO EF ni un `IQueryable`.
  - Méthodes standard seulement : `Get`, `GetMany`, `Create`, `CreateRange`, `Update`, `UpdateRange`, `Remove`, `RemoveRange`. Une sous-entité qui a besoin d'un accès aux données a son propre repository.
  - Aucune logique métier, aucune agrégation de plusieurs domaines (rôle des Providers).
  - `GetMany` : `AsNoTracking`, `Include` many-to-one seulement, jamais d'`Include` de collection (produit cartésien).
  - Jamais `_context.AutreDbSet` pour lire une autre table : passer par les navigations.
  - Jamais de filtre à travers une navigation collection (`.Where(x => x.Children.Any(…))`) : un Provider résout d'abord les identifiants.
  - Seuls les repositories injectent le `DbContext` ; un service ou un handler passe par l'interface.
- **Filtres** (`Domain/Repositories/Filters/`). Au pluriel (`{Entités}Filter`), avec des listes uniquement (`Ids`, `Codes`) : jamais un singulier et un pluriel pour le même champ, l'appelant écrit `new[] { id }`. Un `Complete{Entités}Filter` reprend le filtre de base et ajoute les propriétés résolues par le Provider.
- **Modèles.** `{Entité}Details` (renvoyé par `Get`) hérite de `{Entité}Infos` (renvoyé par `GetMany`). Préférer dupliquer une entité plutôt qu'introduire des clés étrangères conditionnelles (contraintes XOR).
- **Requêtes.** Filtrer, paginer et projeter en base (`Where`, `Select`, `Skip/Take`) ; jamais `ToList()` puis filtrer en mémoire. `AsNoTracking()` pour une lecture. Attention aux N+1 : charger ce dont on a besoin en une requête.
- **PostgreSQL d'abord.** Le code peut utiliser `EF.Functions` et `jsonb` ; c'est pourquoi les tests tournent sur un vrai PostgreSQL et non sur un fournisseur en mémoire.
- **Migrations.** Générées par `dotnet ef migrations add`, jamais écrites à la main ; ni le `ModelSnapshot` ni un `*.Designer.cs` ne s'éditent. Relire la migration générée : `Up` contient exactement le changement voulu (des opérations inattendues signalent un modèle déjà désynchronisé : s'arrêter et le dire), `Down` en est l'inverse. Une migration fusionnée ne se modifie plus : on en crée une nouvelle. Une migration qui supprime ou transforme des données se signale dans la PR, avec la façon de la tester sur une copie.
- **Données de référence** (traductions, permissions, pages, modèles) : elles vivent dans les fixtures du projet de migrations. On modifie la fixture, puis on génère la migration, qui produit les `InsertData` / `UpdateData` / `DeleteData` ; jamais de SQL écrit à la main. Un nouvel identifiant est un Guid neuf, jamais recopié.
- **Séparer les bases.** Une base de télémétrie ou de séries temporelles ne se requête pas par le contexte de configuration, et les deux contextes ne se mélangent pas dans une même requête.
- **Suppressions.** Suivre la règle du dépôt (suppression physique ou logique) sans la mélanger. Une suppression en cascade se déclare dans la configuration EF, pas par une boucle dans un handler.
- **Concurrence.** Une mise à jour qui lit puis écrit un état partagé (compteur, statut) se protège (jeton de concurrence, verrou, requête atomique).
