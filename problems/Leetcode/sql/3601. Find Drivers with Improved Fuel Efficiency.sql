-- Write your PostgreSQL query statement below
WITH avg AS (
SELECT
driver_id,
AVG(distance_km / fuel_consumed) FILTER (WHERE EXTRACT(MONTH FROM trip_date) <= 6) AS a1,
AVG(distance_km / fuel_consumed) FILTER (WHERE EXTRACT(MONTH FROM trip_date) > 6) AS a2
FROM trips
GROUP BY driver_id
)

SELECT
drivers.driver_id,
drivers.driver_name,
ROUND(a1, 2) AS first_half_avg,
ROUND(a2, 2) AS second_half_avg,
ROUND(a2 - a1, 2) AS efficiency_improvement
FROM avg
JOIN drivers ON drivers.driver_id = avg.driver_id
WHERE a2 > a1
ORDER BY efficiency_improvement DESC, driver_name;