#!/usr/bin/env python3
"""Eiwa registry builder: one machine-readable index of every skill, agent and command.

Walks a skills library (this repo by default), reads each SKILL.md frontmatter,
de-duplicates dual-published skills (the same skill shipped as a standalone plugin
and inside a domain bundle), and files every entry under one of Eiwa's ten Houses.
If a private overlay file exists (projects + installed capabilities), skills are
also tagged with the projects that use them. The overlay never leaves your machine:
it is read, never written, and is not part of the repo.

Exit codes:
  0  registry built
  1  no skills found under --root
  2  usage / IO error

Examples:
  python3 eiwa_registry.py --stats
  python3 eiwa_registry.py --output ~/.config/eiwa/registry.json
  python3 eiwa_registry.py --projects ~/.config/eiwa/projects.json --json
  python3 eiwa_registry.py --sample --json
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from datetime import date

SKIP_DIRS = {
    ".git", ".codex", ".gemini", ".hermes", ".vibe", "node_modules", "docs",
    "site", "audit", "eval-workspace", "__pycache__", ".venv", "venv",
    "templates", "vendor",
}

# Top-level folder -> House. Name overrides below take precedence.
DIR_HOUSE = {
    "c-level-advisor": "strategy", "c-level-agents": "strategy",
    "product-team": "product",
    "engineering": "build", "engineering-team": "build", "agent-launcher": "build",
    "marketing-skill": "grow", "marketing": "grow", "business-growth": "grow",
    "commercial": "grow",
    "ra-qm-team": "comply", "compliance-os": "comply",
    "business-operations": "operate", "project-management": "operate",
    "productivity": "operate", "finance": "operate",
    "research": "know", "research-ops": "know", "markdown-html": "know",
    "video": "create", "loop-library": "learn", "eiwa": "govern",
}

HOUSES = {
    "govern": "Eiwa itself: routing, gates, rules, decision and lesson ledger",
    "strategy": "Executive judgement, decisions, boardroom, founder mode",
    "product": "Discovery, roadmaps, specs, research into users",
    "build": "Engineering, architecture, security, data, AI and agents",
    "design": "UI/UX, design systems, accessibility, brand expression",
    "grow": "Marketing, sales, pricing, partnerships, revenue",
    "comply": "Regulation, privacy, quality systems, audits, risk",
    "operate": "Operations, projects, finance, personal productivity",
    "know": "Research, evidence, documents and knowledge publishing",
    "create": "Video, motion and media production",
    "learn": "Self-learning: memory, retros, self-evaluation, skill improvement",
}

LEARN_NAMES = {
    "self-eval", "skill-retro", "skillopt-sleep", "self-improving-agent",
    "agent-memory", "memory-engineering", "llm-wiki", "write-a-skill",
    "handoff", "session-handoff", "agent-run-forensics", "skill-tester",
    "agent-regression-evals", "reflect", "weekly-review",
}
DESIGN_PAT = re.compile(r"(^|-)(ui|ux|hig|a11y|accessibility|brand|figma)(-|$)|design-(system|qa)|epic-design")

SAMPLE_SKILLS = [
    {"name": "self-eval", "description": "Grade finished work honestly.", "path": "engineering/skills/self-eval", "top": "engineering"},
    {"name": "gdpr-audit-prep", "description": "Prepare a GDPR audit; privacy data mapping.", "path": "compliance-os/skills/gdpr-audit-prep", "top": "compliance-os"},
    {"name": "pricing-strategist", "description": "Pricing models and packaging.", "path": "commercial/pricing-strategist", "top": "commercial"},
]


def find_root(start: str) -> str:
    cur = os.path.abspath(start)
    while True:
        if os.path.isfile(os.path.join(cur, ".claude-plugin", "marketplace.json")):
            return cur
        parent = os.path.dirname(cur)
        if parent == cur:
            return os.path.abspath(start)
        cur = parent


def read_frontmatter(path: str) -> dict:
    try:
        with open(path, encoding="utf-8") as fh:
            text = fh.read(8000)
    except OSError:
        return {}
    if not text.startswith("---"):
        return {}
    end = text.find("\n---", 3)
    if end == -1:
        return {}
    out, key = {}, None
    for line in text[3:end].splitlines():
        m = re.match(r"^([A-Za-z_-]+):\s*(.*)$", line)
        if m:
            key, val = m.group(1), m.group(2).strip()
            if val in (">", "|", ">-", "|-"):
                val = ""
            out[key] = val.strip("'\"")
        elif key and line.startswith((" ", "\t")) and key == "description":
            out[key] = (out[key] + " " + line.strip()).strip()
    return out


def house_for(name: str, top: str) -> str:
    if name in LEARN_NAMES:
        return "learn"
    base = DIR_HOUSE.get(top, "operate")
    if base in ("build", "product", "know") and DESIGN_PAT.search(name):
        return "design"
    return base


def walk(root: str, leaf: str):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS and not d.startswith(".")]
        if leaf in filenames:
            yield dirpath


def collect_skills(root: str) -> list[dict]:
    by_name: dict[str, dict] = {}
    for d in walk(root, "SKILL.md"):
        rel = os.path.relpath(d, root)
        top = rel.split(os.sep)[0]
        fm = read_frontmatter(os.path.join(d, "SKILL.md"))
        name = fm.get("name") or os.path.basename(d)
        desc = fm.get("description", "")
        entry = by_name.get(name)
        if entry:
            entry["paths"].append(rel)
            continue
        by_name[name] = {"name": name, "description": desc[:400], "paths": [rel], "top": top}
    return list(by_name.values())


def collect_md(root: str, folder: str) -> list[dict]:
    items = {}
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS and not d.startswith(".")]
        if os.path.basename(dirpath) != folder:
            continue
        for f in filenames:
            if not f.endswith(".md") or f in ("README.md", "CLAUDE.md", "TEMPLATE.md"):
                continue
            fm = read_frontmatter(os.path.join(dirpath, f))
            name = fm.get("name") or f[:-3]
            items.setdefault(name, {"name": name, "description": fm.get("description", "")[:240],
                                    "path": os.path.relpath(os.path.join(dirpath, f), root)})
    return sorted(items.values(), key=lambda x: x["name"])


def load_overlay(path: str | None) -> dict:
    candidates = [path] if path else [os.path.expanduser("~/.config/eiwa/projects.json")]
    for p in candidates:
        if p and os.path.isfile(p):
            with open(p, encoding="utf-8") as fh:
                data = json.load(fh)
            data["_source"] = p
            return data
    return {}


def tag_projects(skills: list[dict], overlay: dict) -> None:
    projects = overlay.get("projects", [])
    for s in skills:
        s["projects"] = []
    for p in projects:
        core = set(p.get("core_skills", []))
        kws = [k.lower() for k in p.get("keywords", [])]
        for s in skills:
            hay = (s["name"] + " " + s["description"]).lower()
            if s["name"] in core or any(re.search(r"\b" + re.escape(k) + r"\b", hay) for k in kws):
                s["projects"].append(p["id"])


def build(root: str, overlay: dict, sample: bool) -> dict:
    if sample:
        skills = [dict(s, paths=[s.pop("path")]) for s in [dict(x) for x in SAMPLE_SKILLS]]
        agents, commands = [], []
    else:
        skills = collect_skills(root)
        agents = collect_md(root, "agents")
        commands = collect_md(root, "commands")
    for s in skills:
        s["house"] = house_for(s["name"], s.pop("top"))
        s["dual_published"] = len(s["paths"]) > 1
    for item in overlay.get("installed", []):
        if not item.get("name") or any(s["name"] == item["name"] for s in skills):
            continue
        skills.append({"name": item["name"], "description": item.get("description", "")[:400],
                       "paths": ["installed:" + item.get("plugin", "session")],
                       "house": item.get("house", "operate") if item.get("house") in HOUSES else "operate",
                       "dual_published": False, "installed": True})
    tag_projects(skills, overlay)
    skills.sort(key=lambda s: (s["house"], s["name"]))
    counts = {h: 0 for h in HOUSES}
    for s in skills:
        counts[s["house"]] += 1
    return {
        "schema": "eiwa.registry.v1",
        "built": date.today().isoformat(),
        "root": "<sample>" if sample else root,
        "overlay": bool(overlay),
        "houses": {h: {"purpose": HOUSES[h], "skills": counts[h]} for h in HOUSES},
        "totals": {"skills": len(skills), "agents": len(agents), "commands": len(commands)},
        "skills": skills,
        "agents": agents,
        "commands": commands,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Build the Eiwa registry of skills, agents and commands (JSON with --json).")
    ap.add_argument("--root", help="library root (default: nearest folder holding .claude-plugin/marketplace.json)")
    ap.add_argument("--projects", help="private overlay JSON (default: ~/.config/eiwa/projects.json if present)")
    ap.add_argument("--output", help="write the registry JSON to this file")
    ap.add_argument("--json", action="store_true", help="print the full registry as JSON")
    ap.add_argument("--stats", action="store_true", help="print counts per House only")
    ap.add_argument("--sample", action="store_true", help="run on a built-in 3-skill fixture")
    a = ap.parse_args()

    root = a.root or find_root(os.path.dirname(os.path.abspath(__file__)))
    try:
        overlay = {} if a.sample else load_overlay(a.projects)
    except (OSError, json.JSONDecodeError) as exc:
        print(f"error: cannot read overlay: {exc}", file=sys.stderr)
        return 2
    reg = build(root, overlay, a.sample)
    if not reg["skills"]:
        print(f"error: no SKILL.md found under {root}", file=sys.stderr)
        return 1
    if a.output:
        out = os.path.expanduser(a.output)
        os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
        with open(out, "w", encoding="utf-8") as fh:
            json.dump(reg, fh, indent=1)
    if a.json:
        print(json.dumps(reg, indent=1))
        return 0
    t = reg["totals"]
    print(f"Eiwa registry: {t['skills']} skills, {t['agents']} agents, {t['commands']} commands"
          f"{' (+ private overlay)' if reg['overlay'] else ''}")
    for h, v in reg["houses"].items():
        print(f"  {h:<9} {v['skills']:>4}  {v['purpose']}")
    if a.output:
        print(f"written: {a.output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
