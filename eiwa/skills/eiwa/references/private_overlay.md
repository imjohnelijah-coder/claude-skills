# The private overlay

`~/.config/eiwa/projects.json` holds everything that is the owner's and no one else's. It is read by
`eiwa_registry.py`, `eiwa_route.py` and `eiwa_gate.py`; none of them writes it. Keep it out of every
repository (it is outside any repo by default) and set `chmod 600`.

```json
{
  "owner": "name",
  "standing_rules": [
    {"id": "R1", "level": "CONFIRM", "pattern": "regex over the action", "rule": "plain-words rule"}
  ],
  "projects": [
    {
      "id": "short-id",
      "name": "Display name",
      "status": "active | planning | paused | parked | done",
      "summary": "one line",
      "keywords": ["words that tag a skill to this project"],
      "core_skills": ["skill names always considered for this project"],
      "rules": ["project rules applied in step 3 of the loop"],
      "gates": [{"id": "P1", "level": "SIGN-OFF", "pattern": "regex", "rule": "why"}]
    }
  ],
  "installed": [
    {"name": "skill-name", "plugin": "plugin-or-connector", "house": "comply", "description": "one line"}
  ],
  "backlog": [
    {"id": "short-id", "name": "Display name", "kind": "tool | skill | connector | repo | idea",
     "priority": "now | next | non-priority", "status": "parked | evaluating | adopted | dropped",
     "house": "create", "parked_on": "YYYY-MM-DD", "source": "where it came from", "notes": "one line"}
  ]
}
```

Rules of the overlay:

- `pattern` values are Python regular expressions matched against the lower-cased action text.
- `level` is one of AUTO, CONFIRM, SIGN-OFF, REFUSE. Gates only tighten.
- `keywords` should be specific to the project; broad words tag too many skills.
- Nothing confidential about third parties belongs here unless the owner chooses to keep it.
- `backlog` holds what the owner has met but not adopted: tools, kits, repos and ideas filed for
  later. Parking an item there is how "keep this as non-priority" is recorded, so it is not forgotten
  and not mistaken for something in use. Move it to `installed` (or a project's `core_skills`) when it
  is adopted; mark it `dropped` rather than deleting it, so the reason stays.
- `eiwa_inventory.py` prints projects by status, the backlog by priority, installed tools by House and
  the library's counts in one view; `--strict` exits 3 on a status or priority it does not know.
- A generic starting point is in `assets/projects.example.json`.
