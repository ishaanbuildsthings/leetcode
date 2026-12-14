-- Write your PostgreSQL query statement below
WITH tab AS (
SELECT x, y, COUNT(*) AS frq
FROM Coordinates
GROUP BY x, y
)
SELECT a.x, a.y
FROM tab a
JOIN tab b
ON a.x = b.y
AND a.y = b.x
WHERE a.x <= a.y
AND (a.x != a.y OR a.frq > 1)
ORDER BY a.x, a.y;