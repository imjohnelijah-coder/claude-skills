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
      "status": "active | planning | paused",
      "summary": "one line",
      "keywords": ["words that tag a skill to this project"],
      "core_skills": ["skill names always considered for this project"],
      "rules": ["project rules applied in step 3 of the loop"],
      "gates": [{"id": "P1", "level": "SIGN-OFF", "pattern": "regex", "rule": "why"}]
    }
  ],
  "installed": [
    {"name": "skill-name", "plugin": "plugin-or-connector", "house": "comply", "description": "one line"}
  ]
}
```

Rules of the overlay:

- `pattern` values are Python regular expressions matched against the lower-cased action text.
- `level` is one of AUTO, CONFIRM, SIGN-OFF, REFUSE. Gates only tighten.
- `keywords` should be specific to the project; broad words tag too many skills.
- Nothing confidential about third parties belongs here unless the owner chooses to keep it.
- A generic starting point is in `assets/projects.example.json`.
