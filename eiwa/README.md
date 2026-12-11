# Eiwa — sovereign governance brain

Eiwa is a governance layer over this skills library. It does not replace any skill; it decides
which skill handles a request, whether an action may happen yet, which rules apply, and what is
remembered afterwards.

| Part | File | What it does |
|---|---|---|
| Router | `skills/eiwa/scripts/eiwa_route.py` | Scores every skill against a request and returns the best fits by House |
| Gates | `skills/eiwa/scripts/eiwa_gate.py` | AUTO / CONFIRM / SIGN-OFF / REFUSE for any proposed action |
| Registry | `skills/eiwa/scripts/eiwa_registry.py` | One index of all skills, agents and commands, de-duplicated, by House |
| Ledger | `skills/eiwa/scripts/eiwa_ledger.py` | Decision log and the self-learning lesson ladder |
| Inventory | `skills/eiwa/scripts/eiwa_inventory.py` | One view of projects by status, the backlog by priority, installed tools and the library |
| Constitution | `skills/eiwa/references/constitution.md` | The ten articles Eiwa governs by |
| Code graphs | `skills/eiwa/references/code_graphs.md` | Graph-first rule: code questions go to each repo's graphify graph before raw files |

All five tools are stdlib-only Python, support `--help`, `--sample` and `--json`, and use typed exit codes.

## Private by design

Projects, clients, partners and personal standing rules live in `~/.config/eiwa/projects.json`,
and decisions and lessons in `~/.config/eiwa/ledger.jsonl`. Neither is in this repository. See
`skills/eiwa/references/private_overlay.md`.

## Commands

`/cs-eiwa <request>` · `/cs-eiwa-learn` · `/cs-eiwa-decide` · `/cs-eiwa-registry` · `/cs-eiwa-inventory`, plus the
`cs-eiwa-steward` agent.

## The self-learning loop

Corrections are logged the turn they happen, promoted to "proposed" only after recurring across
sessions and days, and become standing rules only when the owner adopts them. Eiwa drives the
library's learn-House skills on a cadence: `self-eval` per high-stakes deliverable, `skill-retro`
monthly, `skillopt-sleep` nightly when enabled, `self-improving-agent` and `agent-memory` for memory.

MIT licensed.
