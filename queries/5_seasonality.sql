-- 5. When in the year do permits get issued?
-- Compares pools and decks to interior work, as a % of each group's own yearly total.
WITH grouped AS (
    SELECT CAST(strftime('%m', p.issue_date) AS INTEGER) AS month,
           CASE
               WHEN b.name IN ('Deck', 'Deck (with or without roof)', 'Pool', 'Pool with Deck')
                    OR w.name IN ('InGroundPool', 'AboveGroundPool') THEN 'outdoor'
               WHEN w.name LIKE 'Interior%' THEN 'interior'
           END AS kind
    FROM permits p
    JOIN building_types b ON b.building_code = p.building_code
    JOIN work_types w     ON w.work_code = p.work_code
)
SELECT month,
       COUNT(*) AS all_permits,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS pct_all,
       ROUND(100.0 * SUM(kind = 'outdoor') / SUM(SUM(kind = 'outdoor')) OVER (), 1) AS pct_pools_decks,
       ROUND(100.0 * SUM(kind = 'interior') / SUM(SUM(kind = 'interior')) OVER (), 1) AS pct_interior
FROM grouped
GROUP BY month
ORDER BY month;
