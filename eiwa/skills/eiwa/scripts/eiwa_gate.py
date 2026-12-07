#!/usr/bin/env python3
"""Eiwa approval gate: classify a proposed action before anyone acts on it.

Reads an action in plain words ("publish the onboarding redesign", "email all
clients the new rates") and returns the strictest gate it trips:

  AUTO      act, then report
  CONFIRM   show the draft or plan, act on the owner's yes
  SIGN-OFF  stop; the owner must give an explicit, specific go word ("Publish")
  REFUSE    do not do it; say why and offer the compliant alternative

Base gates ship with Eiwa. A private overlay (~/.config/eiwa/projects.json) can
add standing rules and project gates; overlay rules can only tighten a gate,
never loosen one.

Exit codes:
  0  AUTO       1  CONFIRM       3  SIGN-OFF       4  REFUSE       2  usage error

Examples:
  python3 eiwa_gate.py "publish the new onboarding screens"
  python3 eiwa_gate.py --project lovelife "change the booking page colours" --json
  python3 eiwa_gate.py --sample --json
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys

LEVELS = ["AUTO", "CONFIRM", "SIGN-OFF", "REFUSE"]
EXIT = {"AUTO": 0, "CONFIRM": 1, "SIGN-OFF": 3, "REFUSE": 4}

BASE_GATES = [
    {"id": "G1-PUBLISH", "level": "SIGN-OFF",
     "pattern": r"\b(publish|deploy|go live|release|ship to prod|push to (prod|production|main)|merge (in)?to main)\b",
     "rule": "Nothing goes live without the owner's explicit go word. Build, checkpoint, show, then wait."},
    {"id": "G2-SPEND", "level": "SIGN-OFF",
     "pattern": r"\b(buy|purchase|pay|payment|subscribe|subscription|upgrade plan|spend|credits?|invoice|charge|top.?up)\b",
     "rule": "Money moves only on a specific yes that names the amount."},
    {"id": "G3-LEGAL", "level": "SIGN-OFF",
     "pattern": r"\b(sign|contract|agreement|terms|nda|mou|licen[cs]e|lease|filing|incorporat\w*|register (the )?(company|business))\b",
     "rule": "Legal commitments need the owner's sign-off; route to legal skills and flag when outside counsel is warranted."},
    {"id": "G4-DELETE", "level": "SIGN-OFF",
     "pattern": r"\b(delete|drop|wipe|purge|truncate|remove (all|every|the data)|erase|destroy)\b",
     "rule": "Irreversible removal needs sign-off and a backup or export first."},
    {"id": "G5-IRREVERSIBLE", "level": "SIGN-OFF",
     "pattern": r"\b(migrat\w+ (the )?(prod|production|live)|change (the )?pric\w+|raise (the )?(price|rates)|terminate|fire|cancel (the )?(contract|account)|rename the (company|brand))\b",
     "rule": "Hard-to-undo business changes need sign-off with the rollback path stated."},
    {"id": "G6-SEND", "level": "CONFIRM",
     "pattern": r"\b(send|email|e-mail|message|whatsapp|sms|text (the|all)|notify|announce|post (to|on)|tweet|dm)\b",
     "rule": "Outbound messages are drafted first; the owner approves the final text and recipients."},
    {"id": "G7-HEALTH", "level": "CONFIRM",
     "pattern": r"\b(health|medical|patient|clinical|diagnos\w*|biometric|phi|ehr|emr|par-?q|questionnaire|pdpa|npc|hipaa|gdpr|personal data|consent)\b",
     "rule": "Health or personal data: confirm the data location and lawful basis (PDPA/NPC/GDPR) and run a compliance skill before acting."},
    {"id": "G8-DESIGN", "level": "CONFIRM",
     "pattern": r"\b(redesign|restyle|design change|new (screen|layout|theme)|change the (ui|look|colou?rs?|theme|font))\b",
     "rule": "Design changes: show the whole draft (with previous versions kept together) before anything is published."},
    {"id": "G9-CONFIDENTIAL", "level": "REFUSE",
     "pattern": r"(?=.*\b(confidential|undisclosed|under nda|secret partner|not (yet )?public)\b)(?=.*\b(post|publish|share publicly|announce|press|public repo)\b)",
     "rule": "Confidential matters are never published or put in a public repository. Keep them in the private layer."},
    {"id": "G10-CREDENTIALS", "level": "REFUSE",
     "pattern": r"(?=.*\b(api key|password|secret key|private key|access token|card number|bank account)\b)(?=.*\b(commit|post|paste|store in (the )?repo|share|send)\b)",
     "rule": "Credentials and account numbers are never committed, posted or stored in memory; use a secrets manager."},
]

SAMPLE_ACTIONS = [
    "draft the weekly status report",
    "email all clients the new package rates",
    "publish the onboarding redesign",
    "post the confidential partner news on LinkedIn",
]


def load_overlay(path: str | None) -> dict:
    p = path or os.path.expanduser("~/.config/eiwa/projects.json")
    if p and os.path.isfile(p):
        with open(p, encoding="utf-8") as fh:
            return json.load(fh)
    return {}


def overlay_gates(overlay: dict, project: str | None) -> list[dict]:
    gates = []
    for r in overlay.get("standing_rules", []):
        if r.get("pattern") and r.get("level") in LEVELS:
            gates.append({"id": r.get("id", "R-OVERLAY"), "level": r["level"],
                          "pattern": r["pattern"], "rule": r.get("rule", ""), "scope": "standing"})
    for p in overlay.get("projects", []):
        if project and p.get("id") != project:
            continue
        for g in p.get("gates", []):
            if g.get("pattern") and g.get("level") in LEVELS:
                gates.append({"id": g.get("id", p["id"] + "-GATE"), "level": g["level"],
                              "pattern": g["pattern"], "rule": g.get("rule", ""), "scope": p["id"]})
    return gates


def check(action: str, overlay: dict | None = None, project: str | None = None) -> dict:
    text = action.lower()
    hits = []
    for g in BASE_GATES + overlay_gates(overlay or {}, project):
        try:
            if re.search(g["pattern"], text):
                hits.append({k: g[k] for k in ("id", "level", "rule")} | {"scope": g.get("scope", "base")})
        except re.error:
            continue
    level = max((h["level"] for h in hits), key=LEVELS.index, default="AUTO")
    return {"action": action, "project": project, "level": level,
            "tripped": hits, "next": NEXT[level]}


NEXT = {
    "AUTO": "Proceed and report what was done.",
    "CONFIRM": "Prepare the draft or plan, show it, and act only on the owner's yes.",
    "SIGN-OFF": "Stop before the action. State what will happen, what it costs, and how to undo it; wait for the explicit go word.",
    "REFUSE": "Do not do this. Explain the rule in one line and offer the compliant alternative.",
}


def main() -> int:
    ap = argparse.ArgumentParser(description="Classify an action as AUTO / CONFIRM / SIGN-OFF / REFUSE (JSON with --json).")
    ap.add_argument("action", nargs="?", help="the proposed action, in plain words")
    ap.add_argument("--project", help="project id from the private overlay, to apply its gates")
    ap.add_argument("--projects", help="overlay JSON path (default ~/.config/eiwa/projects.json)")
    ap.add_argument("--json", action="store_true", help="print JSON")
    ap.add_argument("--sample", action="store_true", help="classify four built-in example actions")
    a = ap.parse_args()

    if not a.action and not a.sample:
        ap.print_usage(sys.stderr)
        return 2
    try:
        overlay = {} if a.sample else load_overlay(a.projects)
    except (OSError, json.JSONDecodeError) as exc:
        print(f"error: cannot read overlay: {exc}", file=sys.stderr)
        return 2
    results = [check(x) for x in SAMPLE_ACTIONS] if a.sample else [check(a.action, overlay, a.project)]
    if a.json:
        print(json.dumps(results if a.sample else results[0], indent=1))
    else:
        for r in results:
            print(f"[{r['level']}] {r['action']}")
            for h in r["tripped"]:
                print(f"   {h['id']} ({h['scope']}): {h['rule']}")
            print(f"   next: {r['next']}")
    return 0 if a.sample else EXIT[results[0]["level"]]


if __name__ == "__main__":
    sys.exit(main())
