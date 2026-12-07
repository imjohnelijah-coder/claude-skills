---
disable-model-invocation: true
name: "cs-eiwa"
description: "/cs-eiwa <request> — route a request through Eiwa: best skill, House, and the approval gate it trips."
---

# /cs-eiwa — route and gate a request

Run:

```bash
python3 ${CLAUDE_PLUGIN_ROOT}/skills/eiwa/scripts/eiwa_route.py "$ARGUMENTS"
```

Then follow the `eiwa` skill's loop: load the top skill, respect the gate, apply standing rules,
verify, record. Exit 3 means ask one question first; exit 4 means no skill fits.
