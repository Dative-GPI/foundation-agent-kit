#!/usr/bin/env python3
"""Definition of Ready d'une spec (`docs/specs/<id>.md`, gabarit du kit).

Usage : check_spec.py <fichier> [--for-status ready]
Contrôle le frontmatter, les sections obligatoires, le format des critères d'acceptation,
l'absence de texte du gabarit et de question ouverte. Affiche PRÊTE ou NON PRÊTE ; exit 0 ou 1.
"""
import os
import re
import sys

STATUSES = {"draft", "ready", "in-progress", "implemented", "delivered", "abandoned"}
TYPES = {"feature", "bug", "debt"}
SECTIONS = ["Contexte", "Objectif", "Hors périmètre", "Critères d'acceptation", "Modèle de données", "API",
            "Interface", "Librairies externes", "Règles métier et cas limites", "Décisions", "Questions ouvertes"]
MAY_BE_EMPTY = {"Questions ouvertes"}
VERIFICATIONS = {"test", "build", "revue", "manuel"}
PLACEHOLDER = re.compile(r"<[^>\n]{3,}>")


def parse(text: str):
    front, body = {}, text
    match = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if match:
        body = text[match.end():]
        for line in match.group(1).splitlines():
            if ":" in line:
                key, value = line.split(":", 1)
                front[key.strip()] = value.split("#", 1)[0].strip()
    sections, current = {}, None
    for line in body.splitlines():
        heading = re.match(r"^## (.+?)\s*$", line)
        if heading:
            current = heading.group(1)
            sections[current] = []
        elif current:
            sections[current].append(line)
    return front, {name: "\n".join(lines).strip() for name, lines in sections.items()}


def check(path: str, for_status: str = "") -> list:
    with open(path, encoding="utf-8") as handle:
        text = handle.read()
    front, sections = parse(text)
    problems = []
    expected_id = os.path.splitext(os.path.basename(path))[0]
    if front.get("id") != expected_id:
        problems.append(f"frontmatter : `id` doit valoir `{expected_id}` (nom du fichier).")
    if not front.get("title") or PLACEHOLDER.search(front.get("title", "")):
        problems.append("frontmatter : `title` manquant.")
    if front.get("status") not in STATUSES:
        problems.append(f"frontmatter : `status` parmi {', '.join(sorted(STATUSES))}.")
    if front.get("type") not in TYPES:
        problems.append(f"frontmatter : `type` parmi {', '.join(sorted(TYPES))}.")
    for name in SECTIONS:
        if name not in sections:
            problems.append(f"section manquante : « {name} ».")
        elif not sections[name] and name not in MAY_BE_EMPTY:
            problems.append(f"section vide : « {name} » (écrire « Aucun changement » si c'est le cas).")
    if PLACEHOLDER.search(text.split("---", 2)[-1]):
        problems.append("texte du gabarit encore présent (`<…>`).")

    criteria = re.split(r"^### ", sections.get("Critères d'acceptation", ""), flags=re.M)[1:]
    if not criteria:
        problems.append("aucun critère d'acceptation (`### CA-1 — …`).")
    seen = set()
    for block in criteria:
        title = block.splitlines()[0]
        number = re.match(r"CA-(\d+)\s+—\s+\S", title)
        if not number:
            problems.append(f"critère mal titré : « {title} » (attendu `CA-n — intitulé`).")
            continue
        if number.group(1) in seen:
            problems.append(f"CA-{number.group(1)} en double.")
        seen.add(number.group(1))
        for step in ("Étant donné", "Quand", "Alors"):
            if not re.search(rf"^- {step} \S", block, re.M):
                problems.append(f"CA-{number.group(1)} : ligne « {step} » manquante ou vide.")
        verification = re.search(r"^- Vérification : (\w+)", block, re.M)
        if not verification or verification.group(1) not in VERIFICATIONS:
            problems.append(f"CA-{number.group(1)} : « Vérification : test|build|revue|manuel » attendu.")

    open_questions = sections.get("Questions ouvertes", "")
    if (for_status or front.get("status")) in ("ready", "in-progress") and open_questions and open_questions.lower().rstrip(".") != "aucune":
        problems.append("questions ouvertes restantes : une spec prête n'en a aucune.")
    return problems


def main(argv) -> int:
    if not argv:
        print(__doc__, file=sys.stderr)
        return 64
    for_status = argv[argv.index("--for-status") + 1] if "--for-status" in argv else ""
    problems = check(argv[0], for_status)
    if problems:
        print("NON PRÊTE :\n" + "\n".join(f"  - {problem}" for problem in problems))
        return 1
    with open(argv[0], encoding="utf-8") as handle:
        count = len(re.findall(r"^### CA-\d+", handle.read(), re.M))
    print(f"PRÊTE ({count} critère(s) d'acceptation)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
