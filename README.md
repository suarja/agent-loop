# Agent loop · boucle d’amélioration / improvement loop

## Français

Transformer les retours humains en améliorations durables : fiche d’agent, traces, garde-fous,
lecture des essais, mesure par famille d’erreurs, correction dans un contrôle, une règle, un skill
ou un juge. Les corrections sans place restent visibles au début de la session.

Installation :

```sh
claude plugin marketplace add suarja/agent-loop
claude plugin install agent-loop@atelier-agent-loop-public
```

Python 3 suffit ; Git trouve la racine du projet quand il est présent. Depuis votre projet,
appeler le script installé `bin/boucle` (ou ajouter son dossier au `PATH`) :

```sh
boucle note --mots "Vérifier la sortie" --corrige sortie --portee cet-agent --famille controle
boucle range C1 --ou README.md --comme regle
boucle compte
```

Dans ce marketplace, le script est `plugins/agent-loop/bin/boucle`.
Les hooks le trouvent par `${CLAUDE_PLUGIN_ROOT}` ; aucune commande globale n’est installée.
`note`, `range`, `a-ranger`, `compte`, `cas`, `run`, `debut` fonctionnent localement.
Les journaux restent dans `journal/` du projet courant, ou du dossier `--projet`.

| Configuration facultative | Rôle / défaut |
| --- | --- |
| `BOUCLE_JOURNAUX` | Journaux Claude Code / `~/.claude/projects` |
| `ATELIER_IA` ou `traces --atelier` | Vos fiches `veille/agents` / projet courant |
| `BOUCLE_RACINE` ou `traces --racine` | Parent des projets / parent du projet courant |
| `BOUCLE_PAGE_COMMUNE` | URL de votre service de lecture / aucun |

**Non fournis :** serveur des traces, commandes `pipeline`, synchronisation `journal-agents`,
centre de contrôle, fiches et gabarit privés, PostHog et intégrations applicatives.
`traces` refuse clairement si les fiches sont absentes ; il vérifie des fichiers, pas un serveur.
`garde-page` explique l’absence du service si son URL manque. `cas` écrit localement, sans publier.
Dans les skills, fournir ses propres fiches et arrêter toute étape exigeant une intégration absente
avec une explication. Ne pas exécuter les déploiements des exemples historiques.
Les liens publics de recherche peuvent attendre leur autorisation ; aucune page privée d’agents
ou de traces n’est publiée. Sources privées intactes ; licence MIT pour la copie livrée.
Cible : Claude Code ; le catalogue claude.ai refuse les exécutables `bin/`.

## English

Turn human feedback into durable improvements: agent sheet, full traces, guardrails, trial reading,
counts by failure family, and corrections placed in a check, rule, skill or judge. Unplaced
corrections stay visible at session start. Install with
`claude plugin marketplace add suarja/agent-loop`, then
`claude plugin install agent-loop@atelier-agent-loop-public`.

Python 3 runs `bin/boucle`; Git optionally finds your project root. Add the installed `bin` to
`PATH`, or call its full path. Hooks use `${CLAUDE_PLUGIN_ROOT}`. Local commands save journals in
your project (`--projet` overrides it). The optional environment variables above select Claude
journals, your own agent sheets, the parent of your projects, and your own shared reading URL.

**Not included:** the traces server, `pipeline`, `journal-agents`, private control center and
sheets/template, PostHog and application integrations. Missing sheets make `traces` fail clearly;
it checks local files, not a web service. Without `BOUCLE_PAGE_COMMUNE`, the page guard explains
that reading is unavailable. Cases stay local. Supply your own sheets; stop integration steps
whose service is missing. Do not execute historical deployment examples. Research links may
await publication consent. No private agents or traces are hosted publicly. Private sources are
untouched; MIT covers this copy. Intended for Claude Code; claude.ai rejects `bin/` executables.
