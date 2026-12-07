# Loopy (vendored skill)

This folder is a **verbatim copy** of the `loopy` skill from
[Forward-Future/loopy](https://github.com/Forward-Future/loopy)
(`skills/loopy/`, commit `75966cb`). `SKILL.md`, `agents/openai.yaml` and every
file in `references/` are unchanged from upstream (byte-for-byte). Licensed
under the [MIT License](LICENSE) © Forward Future.

Loopy is the current name of the skill this repository already vendors as
[`loop-library/`](../loop-library/). Upstream now keeps `loop-library` only as a
compatibility alias, so use `loopy` for new installs. This copy adds the
workflows the older one lacks: **run** (bounded passes with an evidence
receipt), **debrief** (learn from completed runs), **save/reuse** (project
loops in `LOOPS.md`) and **publish** (submission only after explicit approval).

## What this skill is

An installable guide that helps an agent discover, find, audit, repair, adapt,
craft, run, debrief, save, or prepare repeatable agent loops. A loop is a
bounded feedback system — what to do, how to check it, what to try next, and
when to stop — not permission for endless autonomy.

```text
/loopy Find a published loop for keeping our documentation current.
/loopy Interview me and turn this goal into a loop: [goal]
/loopy Run the loop in LOOPS.md called "docs-sync" and give me the receipt.
/loopy Debrief these run receipts and suggest the smallest fix.
```

## Privacy note

**Publish** submits a loop to Forward Future's public catalog after you approve
the exact preview. Loops that describe private clients, products or data belong
in a project's own `LOOPS.md`, not in the public catalog.

## Published loops

The published loops are not stored here or in the upstream Git tree. The skill
reads the live catalog at runtime:

- <https://signals.forwardfuture.com/loop-library/catalog.json>
- <https://signals.forwardfuture.com/loop-library/llms.txt>

## Updating

Copy `skills/loopy/` from a fresh clone of Forward-Future/loopy, then update
the commit in `.claude-plugin/authoring-notes.json`.
