"""Step 4. Draw the chart in the README. Usage: python3 chart.py (needs matplotlib)"""
import sqlite3
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.ticker import StrMethodFormatter

ROOT = Path(__file__).parent
con = sqlite3.connect(ROOT / "permits.db")
rows = con.execute("""
    SELECT year,
           SUM(CASE WHEN housing_type = 'House' THEN units ELSE 0 END),
           SUM(CASE WHEN housing_type IN ('Townhouse', 'Duplex/triplex') THEN units ELSE 0 END),
           SUM(CASE WHEN housing_type = 'Apartment' THEN units ELSE 0 END)
    FROM new_housing
    WHERE year >= 1999
    GROUP BY year
    ORDER BY year
""").fetchall()
years, houses, towns, apartments = zip(*rows)

plt.rcParams["font.family"] = ["Helvetica", "Arial", "DejaVu Sans"]
fig, ax = plt.subplots(figsize=(10, 5.4), dpi=160)
bottom = [0] * len(years)
for label, values, color in [
    ("Houses", houses, "#257de0"),
    ("Townhouses, duplexes, triplexes", towns, "#f47230"),
    ("Apartments", apartments, "#00b894"),
]:
    ax.bar(years, values, bottom=bottom, width=0.75, color=color, label=label,
           edgecolor="white", linewidth=1)
    bottom = [b + v for b, v in zip(bottom, values)]

ax.set_title("Waterloo went from building houses to building apartments",
             loc="left", fontsize=15, fontweight="bold", pad=46)
ax.text(0, 1.095, "New homes on building permits issued each year, 1999 to December 22, 2026",
        transform=ax.transAxes, fontsize=10.5, color="#666666")
ax.legend(loc="lower left", bbox_to_anchor=(-0.01, 0.99), ncol=3, frameon=False, fontsize=10,
          handlelength=1, handleheight=1, columnspacing=1.5)
ax.yaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
ax.set_xticks(range(2000, 2027, 5))
ax.tick_params(length=0, colors="#666666")
ax.grid(axis="y", color="#e6e6e6", linewidth=0.8)
ax.set_axisbelow(True)
ax.spines[["top", "right", "left"]].set_visible(False)
ax.spines["bottom"].set_color("#bbbbbb")
ax.margins(x=0.01)
fig.text(0.01, 0.005, "Contains information provided by the City of Waterloo under licence.",
         fontsize=8, color="#888888")
fig.tight_layout(rect=(0, 0.02, 1, 1))
fig.savefig(ROOT / "results" / "housing_mix.png")
