# What Waterloo builds: 28 years of building permits in SQL

An analysis of 33,622 City of Waterloo building permits up to December 2026, using SQLite and Python. All but one were issued in 1999 or later.

**Main finding:** houses went from 62% of new homes in 1999-2004 to 8% since 2020. Apartments went from 22% to 85%.

![New homes in Waterloo by type](results/new_homes_by_type.png)

## Findings

| Question | Answer | Query |
|---|---|---|
| How much gets built each year? | Permit value peaked at $765M in 2010 and has averaged about $500M a year over the last three years. | [1](queries/1_permits_by_year.sql) |
| What kind of housing? | 5,677 of the 6,702 new homes since 2020 are apartments. Only 559 are houses. | [2](queries/2_housing_mix.sql) |
| Which streets grew most? | Erb St W added the most homes in the 2010s (1,214), then Phillip St (1,136) and Lester St (955). | [3](queries/3_top_streets.sql) |
| Is growth spread out? | No. Since 2010, 53 large permits (1.7% of new housing permits) account for 55% of new homes. | [4](queries/4_big_buildings.sql) |
| When do permits get issued? | 63% of pool and deck permits come between May and August, compared to 39% for interior work. | [5](queries/5_seasonality.sql) |
| What does a new house cost to build? | The median construction value rose from $105,000 in 1999 to about $590,000 in 2026, not adjusted for inflation. | [6](queries/6_house_cost.sql) |

Full results are in [`results/`](results). The chart and its numbers are in [`new_homes_by_type.xlsx`](results/new_homes_by_type.xlsx).

## Dashboard and Excel version

- [Interactive Tableau dashboard](https://public.tableau.com/app/profile/tanishk.nawander/viz/WhatWaterlooBuilds1999-2026/WhatWaterlooBuilds1999-2026): a map of new homes with a known address, homes by year, and the top 10 streets. Click a year to filter the rest.
- [Excel workbook](results/waterloo_permits_analysis.xlsx): the same data with XLOOKUP and PivotTables. The totals match the SQL results.

## Cleaning the data

The raw file had 33,711 rows. `clean.py` removes 89 and fixes others:

- **87 fake permits.** City staff test their permit software in the live system, and the tests get published. Descriptions include "TEST PERMIT ONLY" and "sfsf". Left in, they would add 512 fake homes to 2026, on top of 761 real ones.
- **1 typo worth $2.8 billion.** A 1999 foundation permit was entered as $2,835,000,000, more than every other permit from 1999 to 2006 combined. Its value is set to NULL.
- **Missing addresses that look real.** 986 permits with no known address are all filed under 715 Conservation Dr. Those are set to NULL so the street doesn't look like a hotspot.
- **Zeros that mean "unknown".** A construction value of $0 is set to NULL so it doesn't drag down the medians.
- 1 duplicate and 1 permit with no date are removed.

## Database

```
addresses ──────┐
permit_types ───┤
building_types ─┼── permits
work_types ─────┘
```

`permits` has one row per permit, and the other four tables describe it. A view called `new_housing` holds permits for brand new homes, and four of the six queries use it.

SQL used: joins, CTEs, a view, `CASE` pivots, and window functions (`LAG`, `RANK`, `ROW_NUMBER`, `FIRST_VALUE`, moving averages, shares of a total).

## Run it

Needs Python 3 and nothing else.

```
python3 build_db.py       # data/*.csv -> permits.db
python3 run_queries.py    # prints each answer and saves it to results/
```

To refresh the data, download the CSV from the [city's portal](https://data.waterloo.ca/datasets/city-of-waterloo-building-permits) and run `python3 clean.py path/to/file.csv` first.

## Limits

- A permit is permission to build. Some projects start late or never finish.
- Additions and conversions aren't counted as new homes, because their unit counts often describe homes that already existed. A few large tower additions are missed as a result.
- Construction values are estimates given on the application, and they don't include land.
- 2026 runs to December 22.

Contains information provided by the City of Waterloo under licence. Downloaded December 23, 2026.
