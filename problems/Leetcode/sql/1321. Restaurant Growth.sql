-- Write your PostgreSQL query statement below
WITH perday AS (
SELECT visited_on, SUM(amount) AS amount
FROM Customer
GROUP BY visited_on
)
SELECT
pd1.visited_on,
SUM(pd2.amount) AS amount,
ROUND(SUM(pd2.amount)/7.0, 2) AS average_amount
FROM perday pd1
JOIN perday pd2
ON pd2.visited_on BETWEEN pd1.visited_on - 6 AND pd1.visited_on
WHERE pd1.visited_on >= ((SELECT MIN(visited_on) FROM Customer)+6)
GROUP BY pd1.visited_on
ORDER BY pd1.visited_on;