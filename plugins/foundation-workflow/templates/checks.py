"""Checks de conventions propres à ce dépôt, chargés par le moteur du kit après les packs.

Un check ne détecte que ce qu'une expression régulière voit sans ambiguïté sur une ligne ajoutée.
Son message dit quoi écrire à la place et `rule` pointe vers la règle écrite qui le justifie.
Calibrer avant d'activer : `conventions.py --all <fichiers conformes>` ne doit rien signaler.
"""
from foundation_kit import Check, is_cs, rx

CHECKS = [
    Check("CS-SAVECHANGES",
          lambda path: is_cs(path) and path.startswith("src/") and "UnitOfWork" not in path,
          rx(r"\bSaveChanges(?:Async)?\s*\("),
          "SaveChanges interdit hors du UnitOfWork : la transaction est validée en fin de pipeline.",
          rule=".claude/rules/data-access.md"),
]
