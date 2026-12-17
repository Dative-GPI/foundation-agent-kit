"""Conventions Vue 3 / TypeScript communes à foundation-shared-ui, à la plateforme et aux extensions."""
from foundation_kit import Check, is_ts, is_vue, rx

RULE = "foundation-vue:vue-standards"

CHECKS = [
    Check("TS-VAR", is_ts, rx(r"(?:^|[;{(]\s*)var\s+[A-Za-z_$]"),
          "`var` interdit : `const`, ou `let` si la variable est réaffectée.", RULE),
    Check("TS-SUPPRESS", is_ts, rx(r"@ts-(?:ignore|expect-error|nocheck)(?!\s*[:\-–—]?\s*\S.{8,})"),
          "Suppression d'erreur TypeScript sans justification : corriger le type, ou expliquer sur la même ligne pourquoi il ne peut pas être exprimé.",
          RULE),
    Check("VUE-SCRIPT-SETUP", is_vue, rx(r"<script\b[^>]*\bsetup\b"),
          "`<script setup>` interdit : `defineComponent({ name, props, emits, setup(props, { emit }) { ... } })`.", RULE),
    Check("VUE-REACTIVE", is_ts, rx(r"(?<![\w.])reactive\s*(?:<[^>]*>)?\s*\("),
          "`reactive()` interdit : `ref()` uniquement.", RULE),
    Check("VUE-STORE", is_ts, rx(r"""from\s*["'](?:pinia|vuex)["']"""),
          "Pinia et Vuex interdits : un état partagé vit dans des `ref` de module exposées par un composable.", RULE),
    Check("VUE-HTTP-IN-COMPONENT", is_vue, rx(r"\bServiceFactory\.http\b|\baxios\s*\.|from\s*[\"']axios[\"']"),
          "Appel HTTP dans un composant : passer par une ServiceFactory (Bones.UI) et le composable du service.", RULE),
    Check("BONES-GETMANY-FILTER", is_ts,
          rx(r"(?<!ComposableFactory\.)\bgetMany\w*\([^;]*,\s*(?:\(\s*\w*\s*(?::[^)]*)?\)|\w+)\s*=>"),
          "Fonction de filtre passée à `getMany` : Bones.UI 1.1 ne l'accepte plus, le filtrage est fait par l'API.", RULE),
]
