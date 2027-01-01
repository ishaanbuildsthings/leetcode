-- Write your PostgreSQL query statement below
WITH avail AS (
SELECT
c.seat_id,
c.seat_id - (SELECT SUM(CASE WHEN d.free = 1 THEN 1 ELSE 0 END) FROM Cinema d WHERE d.seat_id <= c.seat_id) AS g
FROM Cinema c
WHERE c.free = 1
),

runs AS (
SELECT
MIN(seat_id) AS first_seat_id,
MAX(seat_id) AS last_seat_id,
COUNT(*) AS consecutive_seats_len
FROM avail
GROUP BY g
)

SELECT
first_seat_id,
last_seat_id,
consecutive_seats_len
FROM runs
WHERE consecutive_seats_len = (SELECT MAX(consecutive_seats_len) FROM runs)
ORDER BY first_seat_id;