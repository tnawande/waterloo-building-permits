-- 6. How has the construction value of a new detached house changed?
-- SQLite has no MEDIAN, so number the houses from cheapest to most expensive within
-- each year and average the middle one or two. The median ignores typos and mansions.
WITH ordered AS (
    SELECT year,
           value,
           ROW_NUMBER() OVER (PARTITION BY year ORDER BY value) AS position,
           COUNT(*) OVER (PARTITION BY year) AS houses
    FROM new_housing
    WHERE building_type IN ('Single Detached Dwelling', 'Detached House (1 or 2 Units)')
      AND units = 1
      AND value IS NOT NULL
      AND year >= 1999
),
medians AS (
    SELECT year, houses, AVG(value) AS median_value
    FROM ordered
    WHERE position IN ((houses + 1) / 2, (houses + 2) / 2)
    GROUP BY year, houses
)
SELECT year,
       houses,
       CAST(ROUND(median_value) AS INTEGER) AS median_value,
       ROUND(median_value / FIRST_VALUE(median_value) OVER (ORDER BY year), 1) AS times_1999
FROM medians
ORDER BY year;
