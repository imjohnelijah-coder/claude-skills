#!/usr/bin/env python3
"""Eiwa inventory: one view of everything the owner currently has.

Reads the private overlay (projects, backlog, installed tools) and the skills
library, and prints a single inventory:

  1. Projects, grouped by status (active, planning, paused, parked)
  2. Backlog, grouped by priority (now, next, non-priority) - tools, kits,
     repos and ideas filed for later, so nothing parked is forgotten
  3. Installed tools and connectors, grouped by House
  4. The skills library, counted by House

The overlay is read, never written. Nothing here leaves the machine.

Exit codes:
  0  inventory printed
  1  no overlay found (run with --projects PATH, or --sample)
  2  usage / IO error
  3  --strict and the overlay has entries with unknown status or priority

Examples:
  python3 eiwa_inventory.py
  python3 eiwa_inventory.py --markdown --output ~/.config/eiwa/INVENTORY.md
  python3 eiwa_inventory.py --projects ./projects.json --json
  python3 eiwa_inventory.py --sample
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import date

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import eiwa_registry  # noqa: E402

PROJECT_STATUSES = ["active", "planning", "paused", "parked", "done"]
BACKLOG_PRIORITIES = ["now", "next", "non-priority"]
BACKLOG_STATUSES = ["parked", "evaluating", "adopted", "dropped"]

SAMPLE_OVERLAY = {
    "owner": "Sample Owner",
    "projects": [
        {"id": "studio-app", "name": "Studio client app", "status": "active",
         "summary": "Client portal for a training studio.", "core_skills": ["design-qa"]},
        {"id": "course", "name": "Trainer course", "status": "planning", "summary": "Module-based course."},
        {"id": "old-site", "name": "Old marketing site", "status": "parked", "summary": "Replaced by the app."},
    ],
    "backlog": [
        {"id": "motion-kit", "name": "Animation skill kit", "kind": "tool", "priority": "non-priority",
         "status": "parked", "house": "create", "parked_on": "2026-12-07",
         "notes": "Set up once; install on the owner's machine when animation work starts."},
        {"id": "builder-swap", "name": "Second app builder", "kind": "tool", "priority": "next",
         "status": "evaluating", "house": "build", "notes": "Weighing it as a replacement."},
    ],
    "installed": [
        {"name": "crm-connector", "plugin": "crm", "house": "grow", "description": "Contacts and deals."},
    ],
}


def load(path: str | None, sample: bool) -> dict:
    if sample:
        return json.loads(json.dumps(SAMPLE_OVERLAY))
    return eiwa_registry.load_overlay(path)


def problems(overlay: dict) -> list[str]:
    out = []
    for p in overlay.get("projects", []):
        if p.get("status", "active") not in PROJECT_STATUSES:
            out.append(f"project {p.get('id')}: unknown status '{p.get('status')}'")
    for b in overlay.get("backlog", []):
        if b.get("priority", "non-priority") not in BACKLOG_PRIORITIES:
            out.append(f"backlog {b.get('id')}: unknown priority '{b.get('priority')}'")
        if b.get("status", "parked") not in BACKLOG_STATUSES:
            out.append(f"backlog {b.get('id')}: unknown status '{b.get('status')}'")
    return out


def group(items: list[dict], key: str, order: list[str], default: str) -> dict[str, list[dict]]:
    out: dict[str, list[dict]] = {k: [] for k in order}
    for it in items:
        out.setdefault(it.get(key, default), []).append(it)
    return {k: v for k, v in out.items() if v}


def build(overlay: dict, root: str, sample: bool) -> dict:
    reg = eiwa_registry.build(root, overlay, sample)
    installed: dict[str, list[dict]] = {}
    for it in overlay.get("installed", []):
        h = it.get("house", "operate")
        installed.setdefault(h if h in eiwa_registry.HOUSES else "operate", []).append(it)
    return {
        "schema": "eiwa.inventory.v1",
        "built": date.today().isoformat(),
        "owner": overlay.get("owner", ""),
        "overlay": overlay.get("_source", "<sample>" if sample else ""),
        "projects": group(overlay.get("projects", []), "status", PROJECT_STATUSES, "active"),
        "backlog": group(overlay.get("backlog", []), "priority", BACKLOG_PRIORITIES, "non-priority"),
        "installed": dict(sorted(installed.items())),
        "library": {h: v["skills"] for h, v in reg["houses"].items()},
        "library_totals": reg["totals"],
        "problems": problems(overlay),
    }


def render_text(inv: dict) -> str:
    lines = [f"Eiwa inventory{' for ' + inv['owner'] if inv['owner'] else ''} ({inv['built']})", ""]
    lines.append("PROJECTS")
    for status, items in inv["projects"].items():
        lines.append(f"  {status} ({len(items)})")
        for p in items:
            lines.append(f"    - {p.get('name', p.get('id'))}: {p.get('summary', '')}".rstrip(": "))
    if not inv["projects"]:
        lines.append("  (none in overlay)")
    lines += ["", "BACKLOG"]
    for prio, items in inv["backlog"].items():
        lines.append(f"  {prio} ({len(items)})")
        for b in items:
            tag = f"[{b.get('status', 'parked')}{', ' + b['house'] if b.get('house') else ''}]"
            lines.append(f"    - {b.get('name', b.get('id'))} {tag} {b.get('notes', '')}".rstrip())
    if not inv["backlog"]:
        lines.append("  (empty)")
    lines += ["", "INSTALLED TOOLS AND CONNECTORS"]
    for house, items in inv["installed"].items():
        lines.append(f"  {house}: " + ", ".join(i.get("name", "?") for i in items))
    if not inv["installed"]:
        lines.append("  (none listed)")
    t = inv["library_totals"]
    lines += ["", f"SKILLS LIBRARY ({t['skills']} skills, {t['agents']} agents, {t['commands']} commands)"]
    for house, n in inv["library"].items():
        lines.append(f"  {house:<9} {n:>4}")
    if inv["problems"]:
        lines += ["", "OVERLAY PROBLEMS"] + [f"  - {p}" for p in inv["problems"]]
    return "\n".join(lines)


def render_markdown(inv: dict) -> str:
    md = [f"# Eiwa inventory{' — ' + inv['owner'] if inv['owner'] else ''}", "",
          f"Built {inv['built']}. Generated by `eiwa_inventory.py`; edit the overlay, not this file.", ""]
    md += ["## Projects", ""]
    if inv["projects"]:
        md += ["| Status | Project | Summary |", "|---|---|---|"]
        for status, items in inv["projects"].items():
            for p in items:
                md.append(f"| {status} | {p.get('name', p.get('id'))} | {p.get('summary', '')} |")
    else:
        md.append("_None in the overlay._")
    md += ["", "## Backlog", ""]
    if inv["backlog"]:
        md += ["| Priority | Item | Kind | Status | House | Notes |", "|---|---|---|---|---|---|"]
        for prio, items in inv["backlog"].items():
            for b in items:
                md.append(f"| {prio} | {b.get('name', b.get('id'))} | {b.get('kind', '')} | "
                          f"{b.get('status', 'parked')} | {b.get('house', '')} | {b.get('notes', '')} |")
    else:
        md.append("_Empty._")
    md += ["", "## Installed tools and connectors", ""]
    if inv["installed"]:
        md += ["| House | Tools |", "|---|---|"]
        for house, items in inv["installed"].items():
            md.append(f"| {house} | " + ", ".join(i.get("name", "?") for i in items) + " |")
    else:
        md.append("_None listed._")
    t = inv["library_totals"]
    md += ["", f"## Skills library ({t['skills']} skills, {t['agents']} agents, {t['commands']} commands)", "",
           "| House | Skills |", "|---|---|"]
    md += [f"| {h} | {n} |" for h, n in inv["library"].items()]
    if inv["problems"]:
        md += ["", "## Overlay problems", ""] + [f"- {p}" for p in inv["problems"]]
    return "\n".join(md) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description="Print one inventory of projects, backlog, installed tools and the skills library.")
    ap.add_argument("--projects", help="private overlay JSON (default: ~/.config/eiwa/projects.json)")
    ap.add_argument("--root", help="library root (default: nearest folder holding .claude-plugin/marketplace.json)")
    ap.add_argument("--json", action="store_true", help="print the inventory as JSON")
    ap.add_argument("--markdown", action="store_true", help="print the inventory as Markdown")
    ap.add_argument("--output", help="also write the printed inventory to this file")
    ap.add_argument("--strict", action="store_true", help="exit 3 when the overlay has unknown statuses or priorities")
    ap.add_argument("--sample", action="store_true", help="run on a built-in sample overlay")
    a = ap.parse_args()

    root = a.root or eiwa_registry.find_root(os.path.dirname(os.path.abspath(__file__)))
    try:
        overlay = load(a.projects, a.sample)
    except (OSError, json.JSONDecodeError) as exc:
        print(f"error: cannot read overlay: {exc}", file=sys.stderr)
        return 2
    if not overlay:
        print("error: no overlay found at ~/.config/eiwa/projects.json; pass --projects PATH or --sample "
              "(schema: references/private_overlay.md)", file=sys.stderr)
        return 1
    inv = build(overlay, root, a.sample)
    text = (json.dumps(inv, indent=1) if a.json else
            render_markdown(inv) if a.markdown else render_text(inv))
    print(text)
    if a.output:
        out = os.path.expanduser(a.output)
        os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
        with open(out, "w", encoding="utf-8") as fh:
            fh.write(text if text.endswith("\n") else text + "\n")
        os.chmod(out, 0o600)
    return 3 if a.strict and inv["problems"] else 0


if __name__ == "__main__":
    sys.exit(main())
