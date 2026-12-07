---
disable-model-invocation: true
name: "cs-eiwa-learn"
description: "/cs-eiwa-learn [review | adopt <id> | reject <id> | \"lesson text\"] — log a lesson or review the lesson ladder."
---

# /cs-eiwa-learn — the lesson ladder

- With quoted text: log it as a lesson.
  `python3 ${CLAUDE_PLUGIN_ROOT}/skills/eiwa/scripts/eiwa_ledger.py lesson "$ARGUMENTS"`
- `review`: expire stale candidates, list proposed lessons and decisions due.
  `python3 ${CLAUDE_PLUGIN_ROOT}/skills/eiwa/scripts/eiwa_ledger.py review`
- `adopt <id>` or `reject <id>`: only on the owner's word. Adopting prints the rule line to add.

The ladder is described in `${CLAUDE_PLUGIN_ROOT}/skills/eiwa/references/self_learning_loop.md`.
