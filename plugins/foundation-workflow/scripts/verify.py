#!/usr/bin/env python3
"""Vérifie la branche comme la CI, en ne lançant que les étapes que le diff touche.

Les étapes sont déclarées par le dépôt dans `.claude/foundation.toml` :

    [repo]
    base = "origin/dev"

    [[verify.steps]]
    name = "build"
    run = "dotnet build MyExtension.sln -warnaserror"
    when = ["**/*.cs", "**/*.csproj", "Directory.*.props"]

    [[verify.steps]]
    name = "tests"
    run = "dotnet test MyExtension.sln --no-build"
    when = ["**/*.cs", "**/*.csproj"]
    note = "Les tests d'acceptation démarrent PostgreSQL avec Testcontainers : Docker requis."

Deux étapes sont toujours en tête : `conventions` (lignes ajoutées) et `acceptance` (tests
d'acceptation figés). Une étape sans `when` tourne à chaque fois. `{base}` dans `run` est
remplacé par le commit de base.

Usage : verify.py [--base REF] [--all] [--plan] [--skip NOM]... [--report FICHIER]
Logs complets : .verify-logs/<étape>.log
"""
import argparse
import os
import re
import shlex
import subprocess
import sys
import time
from typing import List, Optional, Tuple

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from foundation_kit import base_ref, changed_files, load_config, matches_any, merge_base, repo_root  # noqa: E402

SCRIPTS = os.path.dirname(os.path.abspath(__file__))
LOG_DIR = ".verify-logs"
ERROR_RE = re.compile(r"error|erreur|✕|✘|FAIL|failed|ERR!|violation|Échec", re.I)
ANSI_RE = re.compile(r"\x1b\[[0-9;]*m")


class Step:
    def __init__(self, name: str, command: str, reason: str, cwd: Optional[str] = None, note: str = ""):
        self.name, self.command, self.reason, self.cwd, self.note = name, command, reason, cwd, note


def plan(config: dict, files: List[str], args: argparse.Namespace, ref: str, base: str) -> List[Step]:
    python = shlex.quote(sys.executable)
    steps = [
        Step("conventions", f"{python} {shlex.quote(os.path.join(SCRIPTS, 'conventions.py'))} --base {shlex.quote(ref)}",
             "lignes ajoutées depuis la base"),
        Step("acceptance", f"{python} {shlex.quote(os.path.join(SCRIPTS, 'guard_acceptance.py'))} --base {shlex.quote(ref)}",
             "tests d'acceptation figés"),
    ]
    for declared in (config.get("verify") or {}).get("steps", []):
        when = declared.get("when")
        touched = [path for path in files if matches_any(path, when)] if when else files
        if not args.all and when and not touched:
            continue
        reason = "toujours" if not when else ("--all" if args.all and not touched else f"{len(touched)} fichier(s) concerné(s)")
        steps.append(Step(declared["name"], declared["run"].replace("{base}", base), reason,
                          cwd=declared.get("cwd"), note=declared.get("note", "")))
    return [step for step in steps if step.name not in (args.skip or [])]


def run(step: Step) -> Tuple[bool, float, str]:
    log_path = os.path.join(LOG_DIR, f"{step.name}.log")
    started = time.time()
    with open(log_path, "w", encoding="utf-8") as log:
        log.write(f"$ {step.command}\n\n")
        log.flush()
        result = subprocess.run(step.command, shell=True, cwd=step.cwd, stdout=log, stderr=subprocess.STDOUT, text=True)
    return result.returncode == 0, time.time() - started, log_path


def error_excerpt(log_path: str, limit: int = 25) -> str:
    with open(log_path, encoding="utf-8", errors="replace") as handle:
        lines = [ANSI_RE.sub("", line.rstrip()) for line in handle]
    lines = [line for line in lines[1:] if ERROR_RE.search(line)] or lines[-limit:]
    more = f"\n    … {len(lines) - limit} ligne(s) de plus dans {log_path}" if len(lines) > limit else ""
    return "\n".join(f"    {line}" for line in lines[:limit]) + more


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--base", help="référence de comparaison (défaut : [repo] base, sinon origin/main)")
    parser.add_argument("--all", action="store_true", help="lancer toutes les étapes, quel que soit le diff")
    parser.add_argument("--plan", action="store_true", help="afficher les étapes sans rien lancer")
    parser.add_argument("--skip", action="append", metavar="NOM", help="ne pas lancer cette étape (à signaler dans la PR)")
    parser.add_argument("--report", metavar="FICHIER", help="écrire le tableau des résultats en Markdown")
    args = parser.parse_args()

    os.chdir(repo_root())
    config = load_config(".")
    ref = args.base or base_ref(config)
    base = merge_base(ref)
    if not base:
        print(f"Impossible de calculer merge-base(HEAD, {ref}) : faire `git fetch origin` d'abord.", file=sys.stderr)
        return 2
    if not config:
        print("Pas de .claude/foundation.toml : seules les conventions et la garde des tests d'acceptation tournent.")

    files = changed_files(base, include_deleted=True)
    steps = plan(config, files, args, ref, base)
    print(f"Base : {ref} ({base[:9]}) — {len(files)} fichier(s) modifié(s)")
    for step in steps:
        print(f"  • {step.name:<14} {step.reason}")
    if args.plan:
        return 0

    os.makedirs(LOG_DIR, exist_ok=True)
    results = []
    for step in steps:
        print(f"\n▶ {step.name} …" + (f"  ({step.note})" if step.note else ""), flush=True)
        ok, duration, log_path = run(step)
        results.append((step, ok, duration))
        print(f"{'✔' if ok else '✘'} {step.name} ({duration:.0f} s) — {log_path}")
        if not ok:
            print(error_excerpt(log_path))

    failed = [step.name for step, ok, _ in results if not ok]
    skipped = ", ".join(args.skip or [])
    print("\n" + ("Tout est vert." if not failed else f"Échec : {', '.join(failed)}.") + (f" Étapes sautées : {skipped}." if skipped else ""))

    if args.report:
        rows = "\n".join(f"| {step.name} | {'✅' if ok else '❌'} | {step.reason} | {duration:.0f} s |" for step, ok, duration in results)
        extra = f"\n\nÉtapes sautées : {skipped}." if skipped else ""
        with open(args.report, "w", encoding="utf-8") as handle:
            handle.write(f"Base : `{ref}` (`{base[:9]}`)\n\n| Étape | Résultat | Périmètre | Durée |\n|---|---|---|---|\n{rows}{extra}\n")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
