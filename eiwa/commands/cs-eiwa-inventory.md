---
disable-model-invocation: true
name: "cs-eiwa-inventory"
description: "/cs-eiwa-inventory — one view of projects by status, the parked backlog, installed tools and the skills library."
---

# /cs-eiwa-inventory — what we currently have

```bash
python3 ${CLAUDE_PLUGIN_ROOT}/skills/eiwa/scripts/eiwa_inventory.py --strict
```

Add `--markdown --output ~/.config/eiwa/INVENTORY.md` for a document. To park something as
non-priority, add it to the overlay's `backlog` (schema: `${CLAUDE_PLUGIN_ROOT}/skills/eiwa/references/private_overlay.md`), then rerun.
