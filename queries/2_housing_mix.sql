-- 2. What kind of housing does Waterloo build, and how has that changed?
-- SUM(CASE ...) turns the housing types into columns, one row per period.
SELECT CASE
           WHEN year <= 2004 THEN '1999-2004'
           WHEN year <= 2009 THEN '2005-2009'
           WHEN year <= 2014 THEN '2010-2014'
           WHEN year <= 2019 THEN '2015-2019'
           ELSE '2020-2026'
       END AS period,
       SUM(units) AS new_homes,
       SUM(CASE WHEN housing_type = 'House' THEN units ELSE 0 END) AS houses,
       SUM(CASE WHEN housing_type = 'Townhouse' THEN units ELSE 0 END) AS townhouses,
       SUM(CASE WHEN housing_type = 'Duplex/triplex' THEN units ELSE 0 END) AS duplex_triplex,
       SUM(CASE WHEN housing_type = 'Apartment' THEN units ELSE 0 END) AS apartments,
       ROUND(100.0 * SUM(CASE WHEN housing_type = 'House' THEN units ELSE 0 END) / SUM(units), 1)
           AS pct_houses,
       ROUND(100.0 * SUM(CASE WHEN housing_type = 'Apartment' THEN units ELSE 0 END) / SUM(units), 1)
           AS pct_apartments
FROM new_housing
WHERE year >= 1999
GROUP BY period
ORDER BY period;
