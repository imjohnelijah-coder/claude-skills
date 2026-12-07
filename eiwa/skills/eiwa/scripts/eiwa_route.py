#!/usr/bin/env python3
"""Eiwa router: pick the skills that should handle a request, and the gate it trips.

Scores every registry entry against the request (name hits weigh more than
description hits, House cue words add a bonus, project core skills add a bonus
when --project is given), then runs the approval gate on the same text. The
router never invents a skill: an unmatched request says so and asks.

Exit codes:
  0  routed (clear winner)
  1  routed, but the gate requires CONFIRM / SIGN-OFF before acting
  3  ambiguous: top candidates too close, ask one question first
  4  no skill matched; the request is handled directly or a skill is missing
  5  the gate refuses the action
  2  usage / IO error

Examples:
  python3 eiwa_route.py "audit our privacy policy for PDPA"
  python3 eiwa_route.py --project lovelife "redesign the client onboarding" --json
  python3 eiwa_route.py --sample --json
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import eiwa_gate  # noqa: E402
import eiwa_registry  # noqa: E402

HOUSE_CUES = {
    "strategy": "strategy decide decision board ceo founder vision bet invest pivot",
    "product": "product roadmap discovery spec prd feature backlog persona",
    "build": "code api backend frontend database deploy architecture bug test security app",
    "design": "design redesign ui ux screen layout brand accessibility figma theme mockup icon",
    "grow": "marketing seo campaign sales pricing launch content social linkedin ads",
    "comply": "compliance privacy gdpr pdpa iso audit regulation risk policy consent",
    "operate": "process vendor budget finance plan meeting schedule weekly capacity",
    "know": "research literature evidence study paper report document",
    "create": "video film motion animation reel",
    "learn": "learn lesson mistake memory retro improve evaluate reflect honest grade self",
    "govern": "eiwa govern route gate rule ledger",
}
STOP = set("a an the to of for and or in on with my our we i me you it this that is are be do make help please can run new get use want need".split())
SAMPLE_REQUESTS = ["prepare for a gdpr audit", "price our new coaching packages", "honest review of the work I just finished"]


def stem(word: str) -> str:
    for suf in ("ingly", "ing", "ly", "ed", "es", "s", "e"):
        if word.endswith(suf) and not word.endswith("ss") and len(word) - len(suf) >= 3:
            return word[: -len(suf)]
    return word


def words(text: str) -> set[str]:
    return {stem(t) for t in re.findall(r"[a-z0-9]+", text.lower())}


def near(t: str, pool: set) -> bool:
    """Shared prefix of 5+ letters: partner~partnership, verify~verification."""
    return len(t) >= 5 and any(len(n) >= 5 and len(os.path.commonprefix([t, n])) >= 5 for n in pool)


def tokens(text: str) -> list[str]:
    return [stem(t) for t in re.findall(r"[a-z0-9]+", text.lower()) if t not in STOP and len(t) > 1]


def score(entry: dict, toks: list[str], core: set) -> float:
    name_toks = words(entry["name"])
    desc_toks = words(entry.get("description", ""))
    cue = words(HOUSE_CUES.get(entry.get("house", ""), ""))
    s = 0.0
    for t in toks:
        if t in name_toks:
            s += 3.0
        elif near(t, name_toks):
            s += 2.0
        if t in desc_toks:
            s += 1.0
        elif near(t, desc_toks):
            s += 0.5
    s += 1.0 * sum(1 for t in toks if t in cue)
    if entry["name"] in core:
        s += 2.0
    return s


def route(request: str, registry: dict, overlay: dict, project: str | None, top: int) -> dict:
    toks = tokens(request)
    core = set()
    for p in overlay.get("projects", []):
        if p.get("id") == project:
            core = set(p.get("core_skills", []))
    ranked = sorted(((score(e, toks, core), e) for e in registry["skills"]), key=lambda x: -x[0])
    picks = [{"name": e["name"], "house": e["house"], "score": round(sc, 1), "path": e["paths"][0]}
             for sc, e in ranked[:top] if sc >= 3.0]
    gate = eiwa_gate.check(request, overlay, project)
    if gate["level"] == "REFUSE":
        verdict, code = "REFUSED", 5
    elif not picks:
        verdict, code = "NO-MATCH", 4
    elif len(picks) > 1 and picks[1]["score"] >= picks[0]["score"] * 0.9 and picks[0]["house"] != picks[1]["house"]:
        verdict, code = "AMBIGUOUS", 3
    elif gate["level"] in ("CONFIRM", "SIGN-OFF"):
        verdict, code = "ROUTED-GATED", 1
    else:
        verdict, code = "ROUTED", 0
    return {"request": request, "project": project, "verdict": verdict, "skills": picks,
            "gate": {"level": gate["level"], "tripped": [h["id"] for h in gate["tripped"]], "next": gate["next"]},
            "_exit": code}


def load_registry(path: str | None, overlay_path: str | None, sample: bool) -> tuple[dict, dict]:
    overlay = {} if sample else eiwa_registry.load_overlay(overlay_path)
    if path and os.path.isfile(os.path.expanduser(path)):
        with open(os.path.expanduser(path), encoding="utf-8") as fh:
            return json.load(fh), overlay
    root = eiwa_registry.find_root(os.path.dirname(os.path.abspath(__file__)))
    return eiwa_registry.build(root, overlay, sample), overlay


def main() -> int:
    ap = argparse.ArgumentParser(description="Route a request to skills and its approval gate (JSON with --json).")
    ap.add_argument("request", nargs="?", help="the request in plain words")
    ap.add_argument("--project", help="project id from the private overlay")
    ap.add_argument("--registry", help="prebuilt registry JSON (default: build from the library on the fly)")
    ap.add_argument("--projects", help="overlay JSON path (default ~/.config/eiwa/projects.json)")
    ap.add_argument("--top", type=int, default=5, help="max skills to return (default 5)")
    ap.add_argument("--json", action="store_true", help="print JSON")
    ap.add_argument("--sample", action="store_true", help="route three built-in requests against a fixture registry")
    a = ap.parse_args()
    if not a.request and not a.sample:
        ap.print_usage(sys.stderr)
        return 2
    try:
        registry, overlay = load_registry(a.registry, a.projects, a.sample)
    except (OSError, json.JSONDecodeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    reqs = SAMPLE_REQUESTS if a.sample else [a.request]
    results = [route(r, registry, overlay, a.project, a.top) for r in reqs]
    if a.json:
        clean = [{k: v for k, v in r.items() if k != "_exit"} for r in results]
        print(json.dumps(clean if a.sample else clean[0], indent=1))
    else:
        for r in results:
            print(f"[{r['verdict']}] {r['request']}  (gate: {r['gate']['level']})")
            for p in r["skills"]:
                print(f"   {p['score']:>5}  {p['name']:<32} {p['house']:<9} {p['path']}")
            print(f"   next: {r['gate']['next']}")
    return 0 if a.sample else results[0]["_exit"]


if __name__ == "__main__":
    sys.exit(main())
