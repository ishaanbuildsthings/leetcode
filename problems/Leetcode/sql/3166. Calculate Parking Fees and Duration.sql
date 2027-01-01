-- Write your PostgreSQL query statement below
WITH tots1 AS (
SELECT
car_id,
lot_id,
SUM(fee_paid) AS fee,
SUM(EXTRACT(EPOCH FROM (exit_time - entry_time))) / 3600 AS hours
FROM ParkingTransactions
GROUP BY car_id, lot_id
),

top AS (
SELECT DISTINCT ON (car_id)
car_id,
lot_id
FROM tots1
ORDER BY car_id, hours DESC, lot_id
),

tots2 AS (
SELECT
car_id,
SUM(fee) AS total_fee_paid,
ROUND((SUM(fee) / SUM(hours))::numeric, 2) AS avg_hourly_fee
FROM tots1
GROUP BY car_id
)

SELECT
tots2.car_id,
tots2.total_fee_paid,
tots2.avg_hourly_fee,
top.lot_id AS most_time_lot
FROM tots2
JOIN top ON top.car_id = tots2.car_id
ORDER BY tots2.car_id;