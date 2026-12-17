"""Conventions d'une bibliothèque de composants (type foundation-shared-ui) : le style vit dans `styles/`."""
from foundation_kit import Check, is_vue, rx

RULE = "foundation-vue:vue-standards (references/components.md, « Dans foundation-shared-ui seulement »)"


def is_lib_component(path: str) -> bool:
    return is_vue(path) and path.startswith("src/")


CHECKS = [
    Check("VUE-STYLE-BLOCK", is_lib_component, rx(r"^\s*<style\b"),
          "Pas de `<style>` dans un composant : le SCSS va dans `styles/`, avec des classes `fs-*`.", RULE),
    Check("VUE-LITERAL-STYLE", is_lib_component, rx(r"(?<![:\w-])style=\""),
          "Style littéral : une classe `fs-*` ; `:style` seulement pour une valeur calculée (variable CSS).", RULE),
]
