#!/usr/bin/env python3
"""Eiwa ledger: the decision log and the self-learning loop in one append-only file.

Two record kinds live in ~/.config/eiwa/ledger.jsonl (private, never in a repo):

  decision  what was decided, by whom, why, the options rejected, dissent kept
            verbatim, and a review date. Decisions are only logged after the
            owner approves them; debates are not decisions.
  lesson    a correction or mistake. Lessons climb a ladder and only the owner
            can make one a standing rule:
              candidate -> proposed   when seen in >= 2 sessions on >= 2 distinct
                                      days, or once with --verified evidence
              proposed  -> adopted    only through `adopt <id>` (human step)
              candidate -> expired    when unseen for 90 days (`review` does it)

Text that looks like a credential, card or account number is refused, not
stored. Records are never edited in place: every change is a new line, so the
history of a rule stays traceable (`why <id>`).

Exit codes:
  0  ok        3  refused (sensitive text, or adopt on a non-proposed lesson)
  4  id not found        2  usage / IO error

Examples:
  python3 eiwa_ledger.py lesson "Show the whole draft before publishing design changes" --project lovelife
  python3 eiwa_ledger.py decide "Use Supabase for client health data" --why "PDPA control, RLS" --by owner
  python3 eiwa_ledger.py review
  python3 eiwa_ledger.py adopt L-3f2a9c
  python3 eiwa_ledger.py list --kind decision --json
  python3 eiwa_ledger.py --sample --json
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import tempfile
from datetime import date, datetime, timedelta, timezone

DEFAULT = os.path.expanduser("~/.config/eiwa/ledger.jsonl")
EXPIRE_DAYS = 90
SENSITIVE = [
    (r"\b(?:\d[ -]?){13,19}\b", "card or account number"),
    (r"\b(sk|pk|rk)-[A-Za-z0-9_-]{16,}", "API key"),
    (r"\bAKIA[0-9A-Z]{16}\b", "AWS key"),
    (r"\bgh[pousr]_[A-Za-z0-9]{20,}", "GitHub token"),
    (r"-----BEGIN [A-Z ]*PRIVATE KEY-----", "private key"),
    (r"\b(password|passwd|secret)\s*[:=]\s*\S+", "password"),
    (r"\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.", "JWT"),
]


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def norm(text: str) -> str:
    return " ".join(re.findall(r"[a-z0-9]+", text.lower()))


def lesson_id(text: str) -> str:
    return "L-" + hashlib.sha1(norm(text).encode()).hexdigest()[:6]


def sensitive(text: str) -> str | None:
    for pat, label in SENSITIVE:
        if re.search(pat, text, re.I):
            return label
    return None


def read(path: str) -> list[dict]:
    if not os.path.isfile(path):
        return []
    out = []
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line:
                try:
                    out.append(json.loads(line))
                except json.JSONDecodeError:
                    continue
    return out


def append(path: str, rec: dict) -> None:
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
    try:
        os.chmod(path, 0o600)
    except OSError:
        pass


def lessons_state(records: list[dict]) -> dict[str, dict]:
    """Fold the event log into the current state of every lesson."""
    state: dict[str, dict] = {}
    for r in records:
        if r.get("kind") != "lesson":
            continue
        lid = r["id"]
        s = state.setdefault(lid, {"id": lid, "text": r.get("text", ""), "status": "candidate",
                                   "project": r.get("project"), "sessions": set(), "days": set(),
                                   "verified": False, "first": r["at"], "last": r["at"]})
        ev = r.get("event", "seen")
        if ev == "seen":
            s["sessions"].add(r.get("session") or r["at"])
            s["days"].add(r["at"][:10])
            s["verified"] = s["verified"] or bool(r.get("verified"))
            s["last"] = r["at"]
            if s["status"] in ("candidate", "expired"):
                s["status"] = "candidate"
        elif ev in ("adopted", "expired", "rejected"):
            s["status"] = ev
        if s["status"] == "candidate" and (s["verified"] or (len(s["sessions"]) >= 2 and len(s["days"]) >= 2)):
            s["status"] = "proposed"
    for s in state.values():
        s["seen"] = len(s.pop("sessions"))
        s["days"] = len(s["days"])
    return state


def cmd_lesson(a, path: str) -> int:
    label = sensitive(a.text)
    if label:
        print(f"refused: the lesson contains what looks like a {label}; restate it without the value.", file=sys.stderr)
        return 3
    lid = lesson_id(a.text)
    append(path, {"kind": "lesson", "event": "seen", "id": lid, "text": a.text.strip(), "at": now(),
                  "session": a.session, "project": a.project, "verified": a.verified, "source": a.source})
    s = lessons_state(read(path))[lid]
    print(json.dumps(s) if a.json else f"{lid} [{s['status']}] seen {s['seen']}x over {s['days']} day(s): {s['text']}")
    return 0


def cmd_decide(a, path: str) -> int:
    blob = " ".join(filter(None, [a.text, a.why, a.options, a.dissent]))
    label = sensitive(blob)
    if label:
        print(f"refused: the decision contains what looks like a {label}.", file=sys.stderr)
        return 3
    did = "D-" + hashlib.sha1((a.text + now()).encode()).hexdigest()[:6]
    review = a.review or (date.today() + timedelta(days=90)).isoformat()
    rec = {"kind": "decision", "id": did, "text": a.text.strip(), "why": a.why, "by": a.by,
           "options_rejected": a.options, "dissent": a.dissent, "project": a.project,
           "review_on": review, "at": now()}
    append(path, rec)
    print(json.dumps(rec) if a.json else f"{did} logged (review on {review}): {a.text}")
    return 0


def cmd_adopt(a, path: str) -> int:
    st = lessons_state(read(path))
    s = st.get(a.id)
    if not s:
        print(f"not found: {a.id}", file=sys.stderr)
        return 4
    if s["status"] != "proposed" and not a.force:
        print(f"refused: {a.id} is {s['status']}; only proposed lessons are adopted (use --force for an owner override).", file=sys.stderr)
        return 3
    append(path, {"kind": "lesson", "event": "adopted", "id": a.id, "at": now(), "by": "owner"})
    rule = f"- {s['text']}"
    print(json.dumps({"id": a.id, "status": "adopted", "rule_line": rule}) if a.json
          else f"{a.id} adopted. Add this line to the standing rules (CLAUDE.md ## Lessons or the overlay):\n{rule}")
    return 0


def cmd_reject(a, path: str) -> int:
    if a.id not in lessons_state(read(path)):
        print(f"not found: {a.id}", file=sys.stderr)
        return 4
    append(path, {"kind": "lesson", "event": "rejected", "id": a.id, "at": now(), "by": "owner"})
    print(f"{a.id} rejected")
    return 0


def cmd_review(a, path: str) -> int:
    recs = read(path)
    st = lessons_state(recs)
    cutoff = datetime.now(timezone.utc) - timedelta(days=EXPIRE_DAYS)
    expired = []
    for s in st.values():
        if s["status"] == "candidate" and datetime.fromisoformat(s["last"]) < cutoff:
            append(path, {"kind": "lesson", "event": "expired", "id": s["id"], "at": now()})
            s["status"] = "expired"
            expired.append(s["id"])
    due = [r for r in recs if r.get("kind") == "decision" and r.get("review_on", "9999") <= date.today().isoformat()]
    out = {"proposed": [s for s in st.values() if s["status"] == "proposed"],
           "candidates": [s for s in st.values() if s["status"] == "candidate"],
           "expired_now": expired, "decisions_due_for_review": due}
    if a.json:
        print(json.dumps(out, indent=1))
        return 0
    print(f"Proposed for adoption ({len(out['proposed'])}):")
    for s in out["proposed"]:
        print(f"  {s['id']}  seen {s['seen']}x/{s['days']}d  {s['text']}")
    print(f"Candidates still gathering evidence: {len(out['candidates'])}; expired now: {len(expired)}")
    print(f"Decisions due for review: {len(due)}")
    for d in due:
        print(f"  {d['id']}  {d['text']} (review_on {d['review_on']})")
    return 0


def cmd_list(a, path: str) -> int:
    recs = read(path)
    if a.kind == "lesson":
        items = list(lessons_state(recs).values())
    else:
        items = [r for r in recs if r.get("kind") == "decision"]
    if a.project:
        items = [i for i in items if i.get("project") == a.project]
    if a.json:
        print(json.dumps(items, indent=1))
    else:
        for i in items:
            print(f"{i['id']}  [{i.get('status', i.get('review_on'))}]  {i['text']}")
    return 0


def cmd_why(a, path: str) -> int:
    hist = [r for r in read(path) if r.get("id") == a.id]
    if not hist:
        print(f"not found: {a.id}", file=sys.stderr)
        return 4
    print(json.dumps(hist, indent=1))
    return 0


def run_sample(as_json: bool) -> int:
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "ledger.jsonl")
        t1 = (datetime.now(timezone.utc) - timedelta(days=3)).isoformat(timespec="seconds")
        lid = lesson_id("Show the whole draft before publishing")
        for at, sess in ((t1, "s1"), (now(), "s2")):
            append(path, {"kind": "lesson", "event": "seen", "id": lid, "at": at, "session": sess,
                          "text": "Show the whole draft before publishing", "verified": False})
        append(path, {"kind": "decision", "id": "D-sample", "text": "Keep client data in one region",
                      "why": "privacy law", "by": "owner", "review_on": date.today().isoformat(), "at": now()})
        st = lessons_state(read(path))
        out = {"lessons": list(st.values()), "refused_example": sensitive("card 4111 1111 1111 1111"),
               "decisions": [r for r in read(path) if r["kind"] == "decision"]}
    print(json.dumps(out, indent=1) if as_json else
          f"sample: lesson {lid} -> {st[lid]['status']}; sensitive text refused as '{out['refused_example']}'")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Eiwa decision log and lesson ladder (JSON with --json).")
    ap.add_argument("--ledger", default=DEFAULT, help=f"ledger file (default {DEFAULT})")
    ap.add_argument("--json", action="store_true", help="print JSON")
    ap.add_argument("--sample", action="store_true", help="run a self-contained demo in a temp ledger")
    sub = ap.add_subparsers(dest="cmd")

    p = sub.add_parser("lesson", help="record a correction or mistake (one sighting)")
    p.add_argument("text")
    p.add_argument("--project")
    p.add_argument("--session", help="session id; defaults to the timestamp")
    p.add_argument("--verified", action="store_true", help="the lesson is backed by a check that ran")
    p.add_argument("--source", default="correction", choices=["correction", "self-catch", "retro", "eval"])

    p = sub.add_parser("decide", help="log an owner-approved decision")
    p.add_argument("text")
    p.add_argument("--why", required=True)
    p.add_argument("--by", default="owner")
    p.add_argument("--options", help="options considered and rejected")
    p.add_argument("--dissent", help="dissent, kept verbatim")
    p.add_argument("--project")
    p.add_argument("--review", help="review date YYYY-MM-DD (default +90 days)")

    for name in ("adopt", "reject", "why"):
        p = sub.add_parser(name, help=f"{name} a lesson or record by id")
        p.add_argument("id")
        if name == "adopt":
            p.add_argument("--force", action="store_true", help="owner override: adopt before the recurrence gate")
    sub.add_parser("review", help="expire stale candidates; list proposed lessons and decisions due")
    p = sub.add_parser("list", help="list lessons or decisions")
    p.add_argument("--kind", choices=["lesson", "decision"], default="lesson")
    p.add_argument("--project")

    a = ap.parse_args()
    if a.sample:
        return run_sample(a.json)
    if not a.cmd:
        ap.print_usage(sys.stderr)
        return 2
    path = os.path.expanduser(a.ledger)
    handlers = {"lesson": cmd_lesson, "decide": cmd_decide, "adopt": cmd_adopt, "reject": cmd_reject,
                "review": cmd_review, "list": cmd_list, "why": cmd_why}
    try:
        return handlers[a.cmd](a, path)
    except OSError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
