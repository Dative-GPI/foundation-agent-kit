"""Conventions d'une application qui consomme foundation-shared-ui (plateforme, extensions)."""
from foundation_kit import Check, is_ts, rx

RULE = "foundation-vue:vue-standards"

CHECKS = [
    Check("VUE-APP-MANUAL-IMPORT", is_ts,
          rx(r"""import\s+FS\w+\s+from\s*["']@dative-gpi/foundation-[a-z-]+/components/"""),
          "Import manuel d'un composant `FS*` dans une application : le loader de foundation-shared-ui l'importe automatiquement.",
          RULE),
]
