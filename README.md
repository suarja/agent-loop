# Agent loop

Turn human feedback into durable improvements: describe an agent, keep its trials, classify failures and place corrections in a check, rule, skill or judge. Unplaced corrections remain visible at session start.

Install:

```sh
claude plugin marketplace add suarja/agent-loop
claude plugin install agent-loop@atelier-agent-loop-public
```

Python 3 runs `plugins/agent-loop/bin/boucle`. Git optionally finds the project root. Add the installed `bin` directory to `PATH`, or call its full path. Hooks use `${CLAUDE_PLUGIN_ROOT}`. The plugin's existing French command interface is preserved:

```sh
boucle note --mots "Check the output" --corrige sortie --portee cet-agent --famille controle
boucle range C1 --ou README.md --comme regle
boucle compte
```

Local commands (`note`, `range`, `a-ranger`, `compte`, `cas`, `run`, `debut`) save journals in the current project; `--projet` selects another project.

| Optional setting | Purpose / default |
| --- | --- |
| `BOUCLE_JOURNAUX` | Claude Code journals / `~/.claude/projects` |
| `ATELIER_IA` or `traces --atelier` | Your agent sheets in `veille/agents` / current project |
| `BOUCLE_RACINE` or `traces --racine` | Parent of your projects / parent of current project |
| `BOUCLE_PAGE_COMMUNE` | Your shared reading service URL / none |

The traces server, `pipeline`, `journal-agents`, private control center, sheets and templates, PostHog and application integrations are not included. Missing sheets make `traces` fail clearly; it checks local files rather than a web service. Without `BOUCLE_PAGE_COMMUNE`, `garde-page` explains that shared reading is unavailable. Cases stay local in `journal/`.

Supply your own sheets and stop integration steps whose service is missing. Never execute historical deployment examples. No private agents or traces are hosted publicly. Private sources are untouched; MIT covers this copy. Intended for Claude Code; the claude.ai catalogue rejects `bin/` executables.
