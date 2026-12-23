"""Step 3. Run every query, print it, and save it to results/. Usage: python3 run_queries.py"""
import csv
import sqlite3
from pathlib import Path

ROOT = Path(__file__).parent
con = sqlite3.connect(ROOT / "permits.db")
(ROOT / "results").mkdir(exist_ok=True)

for path in sorted((ROOT / "queries").glob("*.sql")):
    cursor = con.execute(path.read_text())
    header = [column[0] for column in cursor.description]
    rows = cursor.fetchall()

    with open(ROOT / "results" / f"{path.stem}.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)

    print(f"\n{path.stem}")
    table = [header] + [["" if v is None else str(v) for v in row] for row in rows]
    widths = [max(len(row[i]) for row in table) for i in range(len(header))]
    for row in table:
        print("  " + "  ".join(cell.ljust(width) for cell, width in zip(row, widths)))
