"""Conventions .NET communes aux dépôts Foundation (bibliothèques, plateforme, extensions)."""
from foundation_kit import Check, is_cs, is_csproj, rx

RULE = "foundation-dotnet:dotnet-standards"

CHECKS = [
    Check("CS-BLOCKING-ASYNC", is_cs,
          rx(r"\.(?:Wait\s*\(\s*\)|GetAwaiter\s*\(\s*\)\s*\.\s*GetResult\s*\()"),
          "Attente synchrone d'une tâche (`.Wait()`, `GetAwaiter().GetResult()`) : `await` jusqu'en haut de la pile.",
          RULE),
    Check("CS-ASYNC-VOID", is_cs, rx(r"\basync\s+void\b"),
          "`async void` : renvoyer `Task` (une exception d'un `async void` arrête le processus).", RULE),
    Check("CS-PRAGMA-DISABLE", is_cs, rx(r"#pragma\s+warning\s+disable(?!.*//\s*\S.{8,})"),
          "Avertissement désactivé sans justification : corriger la cause, ou dire en commentaire sur la même ligne pourquoi c'est impossible.",
          RULE),
    Check("CS-NEW-HTTPCLIENT", is_cs, rx(r"\bnew\s+HttpClient\s*\("),
          "`new HttpClient()` : passer par `IHttpClientFactory` ou un client typé injecté.", RULE),
    Check("CS-SQL-INTERPOLATION", is_cs,
          rx(r"\b(?:FromSqlRaw|ExecuteSqlRaw(?:Async)?|SqlQueryRaw)\s*(?:<[^>]*>)?\s*\(\s*\$\""),
          "SQL construit par interpolation dans une méthode `Raw` : utiliser `FromSql`/`ExecuteSql` (paramétrés) ou des paramètres explicites.",
          RULE),
    Check("CS-EMPTY-AUTHORIZATIONS", is_cs,
          rx(r"\bAuthorizations\s*(?:=>|=)\s*(?:Enumerable\.Empty<string>\(\)|Array\.Empty<string>\(\)"
             r"|new\s+string\s*\[\s*0?\s*\]\s*(?:\{\s*\})?\s*;|new\s*(?:string)?\s*\[\s*\]\s*\{\s*\}|new\s+List<string>\s*\(\s*\)\s*;)"),
          "Liste d'autorisations vide : elle ne veut jamais dire « ouvert ». Déclarer l'autorisation requise, "
          "ou `new[] { Permissions.AnyMember }` pour un accès ouvert à tout membre, justifié dans la PR.",
          RULE),
    Check("CSPROJ-PACKAGE-VERSION", is_csproj, rx(r"<PackageReference\b[^>]*\bVersion\s*="),
          "Version dans un `PackageReference` : les versions vivent dans `Directory.Packages.props` (gestion centralisée).",
          RULE),
    Check("CSPROJ-TFM", is_csproj, rx(r"<TargetFrameworks?>(?![^<]*\bnet10\.0\b)[^<]*\bnet\d+\.\d+"),
          "Cible .NET autre que `net10.0` : un projet applicatif cible `net10.0` seul (une bibliothèque peut ajouter `netstandard2.x`).",
          RULE),
]
