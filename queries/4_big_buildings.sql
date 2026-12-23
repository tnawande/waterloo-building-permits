-- 4. How much of the new housing comes from a few big buildings?
-- Groups permits by size, then compares each group's share of permits to its share of homes.
-- SUM(...) OVER () is the grand total, so every row can be divided by it.
WITH sized AS (
    SELECT units,
           CASE
               WHEN units = 1 THEN '1 home'
               WHEN units < 10 THEN '2 to 9'
               WHEN units < 100 THEN '10 to 99'
               ELSE '100 or more'
           END AS permit_size
    FROM new_housing
    WHERE year >= 2010
)
SELECT permit_size,
       COUNT(*) AS permits,
       SUM(units) AS new_homes,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS pct_of_permits,
       ROUND(100.0 * SUM(units) / SUM(SUM(units)) OVER (), 1) AS pct_of_homes
FROM sized
GROUP BY permit_size
ORDER BY MIN(units);
