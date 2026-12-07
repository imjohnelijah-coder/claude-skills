---
disable-model-invocation: true
name: "cs-eiwa-registry"
description: "/cs-eiwa-registry — rebuild Eiwa's index of every skill, agent and command, grouped by House."
---

# /cs-eiwa-registry — rebuild the reference index

```bash
python3 ${CLAUDE_PLUGIN_ROOT}/skills/eiwa/scripts/eiwa_registry.py --stats \
  --output ~/.config/eiwa/registry.json
```

Pass `--registry ~/.config/eiwa/registry.json` to `eiwa_route.py` to reuse it.
