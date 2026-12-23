"""Step 2. Load data/*.csv into permits.db. Usage: python3 build_db.py"""
import csv
import sqlite3
from pathlib import Path

ROOT = Path(__file__).parent
DB = ROOT / "permits.db"

DB.unlink(missing_ok=True)
con = sqlite3.connect(DB)
con.execute("PRAGMA foreign_keys = ON")
con.executescript((ROOT / "schema.sql").read_text())

# Lookup tables go first so the foreign keys in permits have something to point to.
for table in ["addresses", "permit_types", "building_types", "work_types", "permits"]:
    with open(ROOT / "data" / f"{table}.csv", newline="", encoding="utf-8") as f:
        reader = csv.reader(f)
        header = next(reader)
        rows = [[value if value != "" else None for value in row] for row in reader]
    marks = ", ".join("?" * len(header))
    con.executemany(f"INSERT INTO {table} ({', '.join(header)}) VALUES ({marks})", rows)
    print(f"{table}: {len(rows)} rows")

con.commit()
con.close()
