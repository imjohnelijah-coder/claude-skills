# Houses and routing

## How a skill gets its House

`eiwa_registry.py` files each skill by the top-level folder it lives in, then applies two overrides:
self-learning skills (self-eval, skill-retro, skillopt-sleep, agent-memory and the rest) go to
**learn**, and engineering, product or knowledge skills whose names mark them as UI, UX, HIG,
accessibility or design-system work go to **design**. Dual-published skills (one skill shipped both
standalone and in a bundle) appear once, with every path listed.

Installed skills from other plugins and connectors are added from the overlay's `installed` list,
with the House the owner gives them, so routing covers the whole environment, not just this library.

## How the router scores

For each skill: +3 for every request word in its name (+2 for a 5-letter shared prefix such as partner~partnership), +1 for every word in its description (+0.5 for a prefix match),
+1 for each House cue word, +2 when it is a core skill of the `--project`. Words are lower-cased
and lightly stemmed ("pricing" matches "price"). Candidates below 3 points are dropped.

- **ROUTED**: a clear winner.
- **AMBIGUOUS**: the runner-up scores within 10% of the leader and sits in a different House. Ask one
  question that names both Houses ("Is this a pricing decision or a launch campaign?").
- **NO-MATCH**: nothing reaches 3 points. Answer directly and log the gap; a gap seen twice is a
  `write-a-skill` candidate.

The router is deterministic on purpose: the same request routes the same way every time, and the
owner can read why.

## Adding a skill

Drop it in the library (or add it to the overlay's `installed` list) and rebuild:
`python3 eiwa_registry.py --output ~/.config/eiwa/registry.json`. Pass that file to `eiwa_route.py
--registry` to skip rebuilding on every call.
