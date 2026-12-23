-- 1. How much gets built in Waterloo each year?
-- LAG gets last year's value. The moving average smooths out years where one
-- huge project skews the total.
WITH yearly AS (
    SELECT strftime('%Y', issue_date) AS year,
           COUNT(*) AS permits,
           SUM(value) / 1000000 AS value_millions
    FROM permits
    WHERE issue_date >= '1999-01-01'
    GROUP BY year
)
SELECT year,
       permits,
       ROUND(value_millions, 1) AS value_millions,
       ROUND(100.0 * (value_millions - LAG(value_millions) OVER (ORDER BY year))
             / LAG(value_millions) OVER (ORDER BY year), 1) AS pct_change,
       ROUND(AVG(value_millions) OVER (ORDER BY year ROWS BETWEEN 2 PRECEDING AND CURRENT ROW), 1)
           AS three_year_avg
FROM yearly
ORDER BY year;
