"""Bibliothèque commune des scripts du kit : configuration du dépôt, git, déclaration des checks.

Les checks de conventions d'un dépôt (`.claude/checks.py`) importent ce module :

    from foundation_kit import Check, rx, is_cs

    CHECKS = [
        Check("CS-SAVECHANGES", lambda p: is_cs(p) and "UnitOfWork" not in p,
              rx(r"\\bSaveChanges(?:Async)?\\s*\\("),
              "SaveChanges interdit : le UnitOfWork valide la transaction en fin de pipeline.",
              rule=".claude/rules/data-access.md"),
    ]
"""
import fnmatch
import os
import re
import subprocess
import sys
from dataclasses import dataclass
from typing import Callable, Dict, List, Optional, Tuple

try:
    import tomllib
except ModuleNotFoundError:  # Python < 3.11
    tomllib = None

CONFIG_PATH = ".claude/foundation.toml"
DEFAULT_BASE = "origin/main"


# --- Configuration -----------------------------------------------------------------------------

def load_config(root: Optional[str] = None) -> Dict:
    """Lit `.claude/foundation.toml`. Un dépôt sans fichier obtient une configuration vide."""
    path = os.path.join(root or repo_root(), CONFIG_PATH)
    if not os.path.isfile(path):
        return {}
    if tomllib is None:
        print("Python 3.11 ou plus est requis pour lire .claude/foundation.toml.", file=sys.stderr)
        sys.exit(2)
    with open(path, "rb") as handle:
        return tomllib.load(handle)


def base_ref(config: Dict) -> str:
    return (config.get("repo") or {}).get("base", DEFAULT_BASE)


def acceptance_globs(config: Dict) -> List[str]:
    return (config.get("acceptance") or {}).get("paths", ["tests/acceptance/**"])


# --- Git ---------------------------------------------------------------------------------------

def git(*args: str) -> str:
    result = subprocess.run(["git", *args], capture_output=True, text=True)
    return result.stdout if result.returncode == 0 else ""


def repo_root() -> str:
    return git("rev-parse", "--show-toplevel").strip() or os.getcwd()


def merge_base(ref: str) -> str:
    return git("merge-base", "HEAD", ref).strip()


def changed_files(base: str, include_deleted: bool = False) -> List[str]:
    """Fichiers modifiés depuis `base`, plus les fichiers non suivis (pas encore ajoutés)."""
    diff_filter = "AMRD" if include_deleted else "AMR"
    files = set(git("diff", "--name-only", f"--diff-filter={diff_filter}", base).split())
    files.update(git("ls-files", "--others", "--exclude-standard").split())
    if include_deleted:
        return sorted(files)
    return sorted(path for path in files if os.path.isfile(path))


_RENAMES: Dict[str, Dict[str, str]] = {}


def _renamed_from(base: str) -> Dict[str, str]:
    if base not in _RENAMES:
        renames = {}
        for line in git("diff", "-M", "--name-status", base).splitlines():
            parts = line.split("\t")
            if len(parts) == 3 and parts[0].startswith("R"):
                renames[parts[2]] = parts[1]
        _RENAMES[base] = renames
    return _RENAMES[base]


def added_lines(base: Optional[str], path: str) -> List[Tuple[int, str]]:
    """Lignes ajoutées (numéro, texte) du fichier de travail par rapport à `base`.

    Sans base, ou pour un fichier non suivi, toutes les lignes comptent. Un fichier déplacé
    est comparé à son ancien chemin : seules ses lignes réellement modifiées comptent.
    """
    tracked = git("ls-files", "--error-unmatch", path) if base else ""
    if not base or not tracked.strip():
        try:
            with open(path, encoding="utf-8", errors="replace") as handle:
                return [(number, text.rstrip("\n")) for number, text in enumerate(handle, 1)]
        except OSError:
            return []
    source = _renamed_from(base).get(path)
    diff = git("diff", "-U0", "-M", "--no-color", base, "--", *([source] if source else []), path)
    lines: List[Tuple[int, str]] = []
    current = 0
    for raw in diff.splitlines():
        if raw.startswith("@@"):
            match = re.search(r"\+(\d+)", raw)
            current = int(match.group(1)) if match else 0
        elif raw.startswith("+") and not raw.startswith("+++"):
            lines.append((current, raw[1:]))
            current += 1
    return lines


def matches_any(path: str, globs: List[str]) -> bool:
    """`fnmatch` où `**/` peut aussi ne rien couvrir (`**/*.cs` accepte `Program.cs`)."""
    for pattern in globs:
        if fnmatch.fnmatch(path, pattern):
            return True
        if pattern.startswith("**/") and fnmatch.fnmatch(path, pattern[3:]):
            return True
    return False


# --- Checks ------------------------------------------------------------------------------------

@dataclass
class Check:
    """Une convention détectable sans ambiguïté sur une ligne ajoutée.

    `applies(chemin)` choisit les fichiers, `matcher(ligne)` détecte la violation, `message` dit
    quoi écrire à la place et `rule` pointe vers le texte qui justifie la règle.
    """
    code: str
    applies: Callable[[str], bool]
    matcher: Callable[[str], bool]
    message: str
    rule: str = ""


def rx(pattern: str, flags: int = 0) -> Callable[[str], bool]:
    compiled = re.compile(pattern, flags)
    return lambda line: compiled.search(line) is not None


def is_cs(path: str) -> bool:
    return path.endswith(".cs") and "/obj/" not in path and "/bin/" not in path and "/Migrations" not in path


def is_csproj(path: str) -> bool:
    return path.endswith(".csproj")


def is_ts(path: str) -> bool:
    return path.endswith((".ts", ".vue")) and "node_modules/" not in path and not path.endswith(".d.ts")


def is_vue(path: str) -> bool:
    return path.endswith(".vue") and "node_modules/" not in path
