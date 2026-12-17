"""Conventions .NET communes aux dépôts Foundation (bibliothèques, plateforme, extensions)."""
import re

from foundation_kit import Check, is_cs, is_csproj, rx

RULE = "foundation-dotnet:dotnet-standards"
STYLE = "foundation-dotnet:dotnet-standards (references/platform.md)"
API = "foundation-dotnet:dotnet-standards (references/api.md)"
DATA = "foundation-dotnet:dotnet-standards (references/data-access.md)"


def is_controller(path: str) -> bool:
    return is_cs(path) and "/Controllers/" in path


def is_in_memory_code(path: str) -> bool:
    """Code qui travaille sur des collections déjà chargées : hors contexte EF, où `Contains` devient un `IN`."""
    return is_cs(path) and ".Context" not in path and "/Repositories/" not in path


def is_application_kernel(path: str) -> bool:
    return is_cs(path) and ".Kernel/" in path and ".Context." not in path


_ROUTE = re.compile(r"\[(?:Http\w+|Route)\(\s*\"(?P<route>[^\"]+)\"")
_NESTED = re.compile(r"[a-z-]+/\{\w+(?::\w+)?\}/[a-z-]+")


def nested_route(line: str) -> bool:
    match = _ROUTE.search(line)
    if not match:
        return False
    route = re.sub(r"^api/[\w/]*?v\d+/", "", match.group("route"))
    route = re.sub(r"^organisations/\{organisationId[^}]*\}/?", "", route)
    return _NESTED.search(route) is not None


CHECKS = [
    Check("CS-RETURN-AWAIT", is_cs, rx(r"\breturn\s+await\b"),
          "`return await` : assigner à une variable, puis `return` (point d'arrêt sur la valeur rendue).", STYLE),
    Check("CS-AWAIT-CHAIN", is_cs, rx(r"(?<![\w>\]])\(\s*await\b[^;]*?\)\s*\.\s*[A-Za-z_]"),
          "`(await x).Method()` : une ligne pour l'`await`, une pour la transformation.", STYLE),
    Check("CS-CONTAINS-MATCH", is_in_memory_code,
          rx(r"\.Where\(\s*\(?\s*(\w+)\s*\)?\s*=>\s*(?!\1\.)[\w.]+\.Contains\(\s*\1\."),
          "Correspondance en mémoire par `.Where(x => ids.Contains(x.Key))` : utiliser `Join` / `GroupJoin`.", STYLE),
    Check("CS-FORBIDDEN-PREFIX", is_cs, rx(r"\b(?:class|interface|record|enum)\s+(?:All|Global|Scoped)[A-Z]"),
          "Préfixe `All`, `Global` ou `Scoped` dans un nom de type : le nom de l'entité suffit.", API),
    Check("CS-CONTROLLER-HEADERS", is_controller, rx(r"\bRequest\.Headers\b"),
          "En-têtes lus dans un contrôleur : passer par les helpers du contrôleur de base ou le fournisseur de contexte.", API),
    Check("CS-CUSTOM-ROUTE", is_controller,
          rx(r"\[(?:Http\w+|Route)\(\s*\"[^\"]*/(?:associate|dissociate|merge|sync|link|unlink)\b", re.I),
          "Endpoint d'opération métier : passer par le CRUD d'une entité (de jointure pour un lien N-N).", API),
    Check("CS-NESTED-ROUTE", is_controller, nested_route,
          "Route imbriquée sous une autre entité : route plate et filtre (`GET /children?parentId=…`).", API),
    Check("CS-DBCONTEXT-INJECTION", is_application_kernel,
          rx(r"[(,]\s*(?:\w*Context|DbContext)\s+\w+\s*[,)]"),
          "`DbContext` injecté hors d'un repository : passer par l'interface de repository de `Domain`.", DATA),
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
