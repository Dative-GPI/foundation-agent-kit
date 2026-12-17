#!/usr/bin/env python3
"""PreToolUse (Bash) : refuse les commandes git et de publication qu'un agent ne lance jamais.

Revue, merge, tag et publication restent humains. Ce garde-fou complète les `permissions.deny`
du dépôt : il s'applique à tout dépôt qui active le plugin, même sans configuration.
Les branches protégées viennent de `[repo] protected` (défaut : main, master, dev, develop).
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from foundation_kit import load_config, repo_root  # noqa: E402

DEFAULT_PROTECTED = ["main", "master", "dev", "develop"]

FORBIDDEN = [
    (r"\bgit\s+push\b[^;&|]*\s(?:--force(?:-with-lease)?|-f)\b", "Force push interdit : l'historique partagé ne se réécrit pas."),
    (r"\bgit\s+push\b[^;&|]*\s--tags\b", "Pousser des tags est une publication : elle reste humaine."),
    (r"\bgit\s+tag\b(?!\s+(?:-l|--list)\b)(?=\s+\S)", "Créer un tag publie une version : c'est une décision humaine."),
    (r"\bgit\s+merge\b(?!\s+--abort\b|-base\b)", "Le merge se fait par la PR, après revue humaine."),
    (r"\b(?:gh\s+pr\s+merge|az\s+repos\s+pr\s+update\b[^;&|]*--status\s+completed)\b", "Le merge d'une PR reste humain."),
    (r"\bgh\s+pr\s+review\b[^;&|]*--approve\b", "Un agent n'approuve pas de PR."),
    (r"\b(?:npm|yarn|pnpm)\s+publish\b|\blerna\s+publish\b|\bdotnet\s+nuget\s+push\b|\bgh\s+release\s+create\b",
     "La publication d'un paquet reste humaine (elle passe par un tag et la CI)."),
]


def protected_push(command: str, protected) -> str:
    for branch in protected:
        if re.search(rf"\bgit\s+push\b[^;&|]*\s(?:\S+:)?(?:refs/heads/)?{re.escape(branch)}(?:\s|$)", command):
            return f"Push direct sur `{branch}` interdit : passer par une branche et une PR."
    return ""


def main() -> int:
    try:
        payload = json.loads(sys.stdin.read() or "{}")
    except ValueError:
        return 0
    command = (payload.get("tool_input") or {}).get("command") or ""
    if not command:
        return 0
    reason = ""
    for pattern, message in FORBIDDEN:
        if re.search(pattern, command):
            reason = message
            break
    if not reason:
        root = repo_root() if os.path.isdir(payload.get("cwd") or ".") else "."
        protected = (load_config(root).get("repo") or {}).get("protected", DEFAULT_PROTECTED)
        reason = protected_push(command, protected)
    if reason:
        print(json.dumps({"hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": reason,
        }}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
