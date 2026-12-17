#!/usr/bin/env python3
"""Vérification déterministe des conventions sur les lignes ajoutées.

Seules les règles qu'une expression régulière détecte sans ambiguïté sont ici ; les autres
relèvent de la relecture. Chaque violation cite la règle qui la justifie.

Les checks viennent des packs du kit activés dans `.claude/foundation.toml` (`[conventions] packs`)
et du fichier de checks propre au dépôt (`[conventions] checks`, par défaut `.claude/checks.py`).

Modes :
  --hook        PostToolUse (Edit|Write|MultiEdit) : lit le JSON du hook sur stdin et contrôle
                les lignes ajoutées du fichier édité par rapport à HEAD. Exit 2 si violation.
  --stop        Stop : contrôle tout le diff de la branche. Bloque une seule fois.
  --base REF    Rapport sur le diff depuis merge-base(HEAD, REF). Exit 1 si violation.
  --all FICHIER...  Contrôle toutes les lignes des fichiers donnés (calibrage d'un nouveau check).
  --list        Affiche les checks actifs.

Désactivation ponctuelle : FOUNDATION_SKIP_CONVENTIONS=1.
"""
import importlib
import importlib.util
import json
import os
import re
import sys
from typing import Iterable, List, Tuple

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from foundation_kit import Check, added_lines, base_ref, changed_files, load_config, merge_base, repo_root  # noqa: E402

PACKS = {"dotnet": "packs.dotnet", "vue": "packs.vue", "vue-app": "packs.vue_app", "vue-lib": "packs.vue_lib"}
DEFAULT_REPO_CHECKS = ".claude/checks.py"
COMMENT_RE = re.compile(r"^\s*(?://(?!\s*@ts-)|\*|/\*|<!--)")


def load_checks(config: dict) -> List[Check]:
    section = config.get("conventions") or {}
    checks: List[Check] = []
    for pack in section.get("packs", []):
        if pack not in PACKS:
            raise SystemExit(f"Pack de conventions inconnu dans .claude/foundation.toml : {pack!r} (connus : {', '.join(PACKS)}).")
        checks.extend(importlib.import_module(PACKS[pack]).CHECKS)
    repo_file = section.get("checks", DEFAULT_REPO_CHECKS)
    if os.path.isfile(repo_file):
        spec = importlib.util.spec_from_file_location("foundation_repo_checks", repo_file)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        checks.extend(getattr(module, "CHECKS", []))
    return checks


def check_lines(checks: List[Check], path: str, lines: Iterable[Tuple[int, str]]) -> List[str]:
    applicable = [check for check in checks if check.applies(path)]
    found = []
    if not applicable:
        return found
    for number, text in lines:
        if COMMENT_RE.match(text):
            continue
        for check in applicable:
            if check.matcher(text):
                rule = f" (règle : {check.rule})" if check.rule else ""
                found.append(f"{path}:{number} [{check.code}] {check.message}{rule}\n    > {text.strip()[:160]}")
    return found


def branch_violations(checks: List[Check], ref: str) -> List[str]:
    base = merge_base(ref) or "HEAD"
    return [violation for path in changed_files(base) for violation in check_lines(checks, path, added_lines(base, path))]


def report(violations: List[str]) -> str:
    return "\n".join([f"{len(violations)} violation(s) de convention sur les lignes ajoutées :", *violations])


def read_payload() -> dict:
    try:
        raw = sys.stdin.read() if not sys.stdin.isatty() else ""
        return json.loads(raw) if raw.strip() else {}
    except (ValueError, OSError):
        return {}


def main(argv: List[str]) -> int:
    if os.environ.get("FOUNDATION_SKIP_CONVENTIONS") == "1":
        return 0
    os.chdir(repo_root())
    config = load_config(".")
    checks = load_checks(config)

    if argv[:1] == ["--list"]:
        for check in checks:
            print(f"{check.code:<28} {check.message}")
        return 0

    if argv[:1] == ["--hook"]:
        path = ((read_payload().get("tool_input") or {}).get("file_path") or "")
        if not path or not checks:
            return 0
        path = os.path.relpath(path) if os.path.isabs(path) else path
        if path.startswith(".."):
            return 0
        violations = check_lines(checks, path, added_lines("HEAD", path))
        if violations:
            print(report(violations) + "\nCorrige avant de continuer.", file=sys.stderr)
            return 2
        return 0

    if argv[:1] == ["--stop"]:
        if read_payload().get("stop_hook_active") or not checks:
            return 0
        violations = branch_violations(checks, base_ref(config))
        if violations:
            print(report(violations) + "\nCorrige ces violations avant de terminer, ou explique pourquoi l'une d'elles est justifiée.",
                  file=sys.stderr)
            return 2
        return 0

    if argv[:1] == ["--base"] and len(argv) == 2:
        if not merge_base(argv[1]):
            print(f"Impossible de calculer merge-base(HEAD, {argv[1]}) : faire `git fetch` d'abord.", file=sys.stderr)
            return 2
        violations = branch_violations(checks, argv[1])
        print(report(violations) if violations else "Conventions : OK (aucune violation sur les lignes ajoutées).")
        return 1 if violations else 0

    if argv[:1] == ["--all"] and len(argv) > 1:
        violations = [v for path in argv[1:] for v in check_lines(checks, path, added_lines(None, path))]
        print(report(violations) if violations else "Conventions : OK")
        return 1 if violations else 0

    print(__doc__, file=sys.stderr)
    return 64


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
