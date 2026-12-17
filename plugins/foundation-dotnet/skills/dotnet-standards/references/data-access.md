# Accès aux données

- **UnitOfWork.** Une requête = une transaction, validée par le UnitOfWork en fin de pipeline. Un handler ou un repository n'appelle jamais `SaveChanges`.
- **Repositories.** L'interface vit dans le Kernel (`Abstractions`), l'implémentation dans `Context.Kernel`. Un repository renvoie des modèles du domaine, jamais une entité EF ni un `IQueryable` qui sortirait de la couche.
- **Requêtes.** Filtrer, paginer et projeter en base (`Where`, `Select`, `Skip/Take`) ; jamais `ToList()` puis filtrer en mémoire. `AsNoTracking()` pour une lecture. Attention aux N+1 : charger ce dont on a besoin en une requête.
- **PostgreSQL d'abord.** Le code peut utiliser `EF.Functions` et `jsonb` ; c'est pourquoi les tests tournent sur un vrai PostgreSQL et non sur un fournisseur en mémoire.
- **Migrations.** Générées par `dotnet ef migrations add`, jamais écrites ni modifiées à la main après fusion ; le `ModelSnapshot` n'est jamais édité. Une migration qui supprime ou transforme des données se signale dans la PR, avec la façon de la tester sur une copie.
- **Suppressions.** Suivre la règle du dépôt (suppression physique ou logique) sans la mélanger. Une suppression en cascade se déclare dans la configuration EF, pas par une boucle dans un handler.
- **Concurrence.** Une mise à jour qui lit puis écrit un état partagé (compteur, statut) se protège (jeton de concurrence, verrou, requête atomique).
