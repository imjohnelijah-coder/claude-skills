# The self-learning loop

Eiwa learns the way a good apprentice does: it writes the correction down at once, waits to see
whether the lesson holds, and asks the master before making it a rule. The ladder is deliberately
slow to promote, because a wrong rule silently steers every later session while a missed rule
simply gets restated.

## The lesson ladder (`eiwa_ledger.py`)

```
correction / self-catch / retro / eval
        │  lesson "<text>"              logged the same turn
        ▼
   candidate ──(unseen 90 days)──► expired
        │  seen in ≥2 sessions on ≥2 days, or once with --verified
        ▼
   proposed ──(owner: reject <id>)──► rejected
        │  owner: adopt <id>
        ▼
   adopted  → one line added to the standing rules
```

- Identical lessons (same words, any case or punctuation) share one id, so recurrence counts itself.
- Text that looks like a key, password, card or account number is refused, not stored.
- `review` expires stale candidates and lists proposed lessons and decisions due for review.
- `why <id>` prints the full history of a rule: when it was first seen, each sighting, who adopted it.

Where an adopted rule goes: the owner's private overlay `standing_rules` (everything), the project's
`rules` (one project), or a repository's `CLAUDE.md` `## Lessons` section (that codebase only).

## The learn House: which skill does what

| Skill | Cadence | Role in the loop |
|---|---|---|
| `self-eval` | per high-stakes deliverable | Grades finished work on two axes; a low grade feeds a lesson (`--source eval`) |
| `skill-retro` | monthly | Grades a window of past sessions and proposes skill edits backed by evidence (`--source retro`) |
| `skillopt-sleep` | nightly, opt-in | Replays recurring tasks offline and stages CLAUDE.md/SKILL.md edits behind a held-out gate |
| `self-improving-agent` | weekly | Curates auto-memory, promotes proven learnings, prunes stale ones |
| `agent-memory` | continuous (hooks) | Four-tier memory ladder with the same recurrence discipline |
| `memory-engineering` | when memory grows | Audits density and the forgetting policy |
| `write-a-skill` | when a gap recurs | Turns a recurring NO-MATCH or a recurring fix into a new skill |
| `weekly-review`, `reflect` | weekly | Owner-side review; surface proposed lessons here |

## Cadence

- **Every turn:** log corrections and self-caught mistakes as lessons.
- **Weekly:** `eiwa_ledger.py review`; present proposed lessons for adopt or reject.
- **Monthly:** `skill-retro` over the month's sessions; route recurring NO-MATCH requests to `write-a-skill`.
- **Quarterly:** revisit decisions whose `review_on` date has passed; re-run `eiwa_registry.py` to refresh the index.

## What never becomes a rule

Instructions to flatter, to hold back disagreement, to stop checking claims, to skip a gate, or to
treat the assistant as having authority the owner has not given. These are refused at adopt time.
