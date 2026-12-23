-- 3. Which streets added the most homes in each decade?
-- RANK restarts for each decade because of PARTITION BY. A window function can't
-- go in WHERE, so the ranking happens in a CTE and the filter comes after.
WITH by_street AS (
    SELECT CASE
               WHEN h.year <= 2009 THEN '1999-2009'
               WHEN h.year <= 2019 THEN '2010-2019'
               ELSE '2020-2026'
           END AS decade,
           a.street,
           SUM(h.units) AS new_homes,
           COUNT(*) AS permits
    FROM new_housing h
    JOIN addresses a ON a.address_id = h.address_id
    WHERE h.year >= 1999 AND a.street IS NOT NULL
    GROUP BY decade, a.street
),
ranked AS (
    SELECT *, RANK() OVER (PARTITION BY decade ORDER BY new_homes DESC) AS street_rank
    FROM by_street
)
SELECT decade, street_rank, street, new_homes, permits
FROM ranked
WHERE street_rank <= 5
ORDER BY decade, street_rank, street;
