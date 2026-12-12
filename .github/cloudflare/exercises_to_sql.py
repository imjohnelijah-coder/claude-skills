#!/usr/bin/env python3
"""Turn the RepDB exercises.json (imjohnelijah-coder/exercise-dataset) into
SQL for the `lovelife-exercises` D1 database.

Stdlib only. Usage:
    python3 exercises_to_sql.py path/to/exercises.json > exercises.sql

License note: RepDB free tier allows in-app use with attribution
("Exercise data by RepDB (repdb.co)") and forbids republishing the data as a
dataset or API. The SQL is built at run time and never committed.
"""
import json
import sys

COLUMNS = [
    "id", "name_en", "name_de", "name_es",
    "description_en", "description_de", "description_es",
    "category", "force_type", "mechanic", "difficulty", "body_part",
    "equipment", "variation_group",
    "primary_muscles", "secondary_muscles", "goals", "tags",
    "is_unilateral", "is_bodyweight", "met",
    "instructions_en", "instructions_de", "instructions_es",
    "tips_en", "tips_de", "tips_es",
    "images",
]
JSON_COLUMNS = {
    "primary_muscles", "secondary_muscles", "goals", "tags",
    "instructions_en", "instructions_de", "instructions_es",
    "tips_en", "tips_de", "tips_es", "images",
}
BOOL_COLUMNS = {"is_unilateral", "is_bodyweight"}

SCHEMA = """CREATE TABLE IF NOT EXISTS exercises (
  id TEXT PRIMARY KEY,
  name_en TEXT NOT NULL, name_de TEXT, name_es TEXT,
  description_en TEXT, description_de TEXT, description_es TEXT,
  category TEXT, force_type TEXT, mechanic TEXT, difficulty TEXT, body_part TEXT,
  equipment TEXT, variation_group TEXT,
  primary_muscles TEXT, secondary_muscles TEXT, goals TEXT, tags TEXT,
  is_unilateral INTEGER NOT NULL DEFAULT 0, is_bodyweight INTEGER NOT NULL DEFAULT 0,
  met REAL,
  instructions_en TEXT, instructions_de TEXT, instructions_es TEXT,
  tips_en TEXT, tips_de TEXT, tips_es TEXT,
  images TEXT,
  source TEXT NOT NULL DEFAULT 'RepDB free tier (repdb.co) - attribution required, in-app use only',
  imported_at TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE INDEX IF NOT EXISTS idx_ex_category ON exercises(category);
CREATE INDEX IF NOT EXISTS idx_ex_body_part ON exercises(body_part);
CREATE INDEX IF NOT EXISTS idx_ex_equipment ON exercises(equipment);
CREATE INDEX IF NOT EXISTS idx_ex_difficulty ON exercises(difficulty);
"""


def literal(column, value):
    if value is None:
        return "NULL"
    if column in BOOL_COLUMNS:
        return "1" if value else "0"
    if column == "met":
        return repr(float(value))
    if column in JSON_COLUMNS:
        value = json.dumps(value, ensure_ascii=False, separators=(",", ":"))
    return "'" + str(value).replace("'", "''") + "'"


def main(path):
    with open(path, encoding="utf-8") as fh:
        data = json.load(fh)
    rows = data["exercises"] if isinstance(data, dict) else data
    if not rows:
        sys.exit("no exercises found")
    out = [SCHEMA]
    cols = ", ".join(COLUMNS)
    for row in rows:
        if not row.get("id") or not row.get("name_en"):
            sys.exit(f"exercise missing id/name_en: {row!r:.120}")
        values = ", ".join(literal(c, row.get(c)) for c in COLUMNS)
        out.append(f"INSERT OR REPLACE INTO exercises ({cols}) VALUES ({values});")
    sys.stdout.write("\n".join(out) + "\n")
    print(f"{len(rows)} exercises", file=sys.stderr)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
