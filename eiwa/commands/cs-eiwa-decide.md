---
disable-model-invocation: true
name: "cs-eiwa-decide"
description: "/cs-eiwa-decide — log an owner-approved decision with its reason, rejected options, dissent and review date."
---

# /cs-eiwa-decide — record a decision

Ask for anything missing (the reason is required), then run:

```bash
python3 ${CLAUDE_PLUGIN_ROOT}/skills/eiwa/scripts/eiwa_ledger.py decide "<decision>" --why "<reason>" \
  --options "<rejected options>" --dissent "<verbatim dissent>" --project "<id>"
```

Log only what the owner approved. A debate is not a decision. The record shape is in
`${CLAUDE_PLUGIN_ROOT}/skills/eiwa/assets/decision_record_template.md`.
