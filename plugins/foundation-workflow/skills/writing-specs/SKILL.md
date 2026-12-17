---
name: writing-specs
description: Rédige ou complète une spec de fonctionnalité, de bug ou de dette (docs/specs/<id>.md, gabarit du kit) en cherchant les faits dans le code puis en posant les décisions par séries de questions, chacune avec sa réponse recommandée, jusqu'à une spec prête - critères d'acceptation vérifiables, données, API, interface, zéro question ouverte. À utiliser quand on demande d'écrire, cadrer, relire ou compléter une spec ou un besoin, ou de vérifier qu'une spec est prête.
argument-hint: "<id de spec | description du besoin>"
---

# Rédiger une spec prête à implémenter

Une spec est le contrat d'entrée de l'implémentation et des tests d'acceptation. L'agent qui l'implémentera n'aura qu'elle et le code : ce qui n'y est pas sera deviné.

## 1. Démarrer

- Spec existante : lire `docs/specs/<id>.md` en entier.
- Spec nouvelle : choisir un `id` en kebab-case absent de `docs/specs/`, puis copier le gabarit `${CLAUDE_PLUGIN_ROOT}/templates/spec.md` dans `docs/specs/<id>.md`.

## 2. Chercher les faits soi-même

Trouver les faits est le travail de l'agent, pas de l'utilisateur. Avant toute question : l'entité la plus proche déjà implémentée, les fichiers touchés, les autorisations existantes, les fixtures, les tests voisins, et les règles du kit et du dépôt. Remplir directement ce que les faits tranchent, en citant les chemins dans « Contexte ». Ne poser que les **décisions** : besoin métier, arbitrage, priorité, exception à une règle.

## 3. Interroger par séries

Les décisions forment un arbre : chacune ouvre celles qui en dépendent (objectif, périmètre, comportement, données, API, interface, règles métier et cas limites). Chaque série pose **toutes** les décisions dont les prérequis sont tranchés, numérotées, chacune avec sa réponse recommandée, formulée pour que « oui » l'accepte :

```
❓ Q1 — <sujet> : <question, avec les options>
➡ <réponse recommandée, et pourquoi en une phrase>
```

Reporter les réponses dans la spec (« Décisions » ou la section qu'elles remplissent), puis poser la série suivante. Ne jamais inventer une règle métier pour avancer. Sans humain pour répondre, écrire la série dans « Questions ouvertes » et s'arrêter : le silence n'est pas une réponse.

## 4. Rédiger le reste

- **Critères d'acceptation** : un comportement observable par critère, `Étant donné / Quand / Alors`, et une ligne `Vérification : test|build|revue|manuel`. Viser `test` partout où c'est possible ; `manuel` bloque l'automatisation, le signaler. Penser aux refus (sans autorisation, autre organisation, entrée invalide).
- **API** : décrire le contrat du service (requête, résultat, erreurs, autorisation), que les tests d'acceptation viseront, et la route.
- **Exceptions aux règles** : dans « Décisions », avec leur justification, sinon elles seront refusées en relecture.
- **Librairies externes** : lister les changements nécessaires dans Bones, foundation-shared-ui ou Foundation.Clients.

## 5. Valider

```bash
python3 ${CLAUDE_PLUGIN_ROOT}/skills/writing-specs/scripts/check_spec.py docs/specs/<id>.md
```

Corriger jusqu'à `PRÊTE`, puis relire ce que le script ne voit pas : chaque critère est-il testable sans interprétation ? Le modèle de données suffit-il à écrire la migration ? Quelqu'un qui ne connaît pas le besoin pourrait-il implémenter sans poser de question ?

Passer `status` à `ready` est une **décision humaine** : la proposer, ne pas la prendre. Ensuite viennent les tests d'acceptation (`/foundation-workflow:writing-acceptance-tests`).
