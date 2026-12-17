#!/usr/bin/env python3
"""Tests d'acceptation figés : seul le rédacteur de tests les écrit.

Deux usages :
  --hook        PreToolUse (Edit|Write|MultiEdit|NotebookEdit) : refuse l'écriture d'un fichier
                d'acceptation (`[acceptance] paths` de `.claude/foundation.toml`, par défaut
                `tests/acceptance/**`), sauf depuis l'agent `acceptance-test-writer`. C'est un
                garde-fou de session : un script lancé par Bash peut toujours écrire le fichier.
  --base REF    Contrôle de CI, la vraie barrière : échoue si la branche modifie à la fois des
                tests d'acceptation et du code hors des tests. Les tests d'acceptation arrivent
                dans un commit ou une PR à part, relus par un humain avant l'implémentation.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from foundation_kit import acceptance_globs, changed_files, load_config, matches_any, merge_base, repo_root  # noqa: E402

WRITER = "acceptance-test-writer"
TEST_GLOBS = ["tests/**", "test/**", "**/*.Tests/**", "**/*.test.ts", "**/*.spec.ts", "**/*.stories.ts", "docs/**", "**/*.md"]


def deny(reason: str) -> int:
    print(json.dumps({"hookSpecificOutput": {
        "hookEventName": "PreToolUse",
        "permissionDecision": "deny",
        "permissionDecisionReason": reason,
    }}))
    return 0


def hook() -> int:
    try:
        payload = json.loads(sys.stdin.read() or "{}")
    except ValueError:
        return 0
    path = (payload.get("tool_input") or {}).get("file_path") or (payload.get("tool_input") or {}).get("notebook_path") or ""
    if not path:
        return 0
    root = repo_root()
    relative = os.path.relpath(path, root) if os.path.isabs(path) else path
    if relative.startswith(".."):
        return 0
    if not matches_any(relative, acceptance_globs(load_config(root))):
        return 0
    if str(payload.get("agent_type", "")).split(":")[-1] == WRITER or os.environ.get("FOUNDATION_ACCEPTANCE_WRITER") == "1":
        return 0
    return deny(
        f"{relative} est un test d'acceptation figé. L'implémentation ne le modifie pas. "
        "S'il te paraît faux, arrête-toi : décris le désaccord (test, comportement attendu, raison) "
        "et laisse un humain arbitrer. Pour en écrire, passe par l'agent acceptance-test-writer.")


def ci(ref: str) -> int:
    os.chdir(repo_root())
    base = merge_base(ref)
    if not base:
        print(f"Impossible de calculer merge-base(HEAD, {ref}) : faire `git fetch` d'abord.", file=sys.stderr)
        return 2
    files = changed_files(base, include_deleted=True)
    acceptance = [f for f in files if matches_any(f, acceptance_globs(load_config(".")))]
    production = [f for f in files if not matches_any(f, TEST_GLOBS) and not f.startswith(".")]
    if acceptance and production:
        print("La branche modifie des tests d'acceptation et du code de production en même temps :")
        print("  tests d'acceptation : " + ", ".join(acceptance[:10]))
        print("  production : " + ", ".join(production[:10]))
        print("Les tests d'acceptation se livrent à part, relus avant l'implémentation, puis restent figés.")
        return 1
    print("Tests d'acceptation : OK (figés ou livrés seuls).")
    return 0


def main(argv) -> int:
    if argv[:1] == ["--hook"]:
        return hook()
    if argv[:1] == ["--base"] and len(argv) == 2:
        return ci(argv[1])
    print(__doc__, file=sys.stderr)
    return 64


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
