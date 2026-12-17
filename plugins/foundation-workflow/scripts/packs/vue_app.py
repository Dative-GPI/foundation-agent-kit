"""Conventions d'une application qui consomme foundation-shared-ui (plateforme, extensions)."""
from foundation_kit import Check, is_ts, rx

RULE = "foundation-vue:vue-standards"

CHECKS = [
    Check("VUE-APP-MANUAL-IMPORT", is_ts,
          rx(r"""from\s*["']vuetify/components|import\s+(?!type\b)\{?[^;]*\bFS[A-Z]\w*\b[^;]*\}?\s*from\s*["']@dative-gpi/foundation-[a-z-]+/components"""),
          "Import manuel d'un composant Vuetify ou `FS*` dans une application : ils sont importés automatiquement.",
          RULE),
]
