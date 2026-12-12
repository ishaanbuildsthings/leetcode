-- Write your PostgreSQL query statement below
WITH frq AS (
SELECT activity, COUNT(*) AS c
FROM Friends
GROUP BY activity
)
SELECT activity
FROM frq
WHERE c != (SELECT MAX(c) FROM frq)
AND c != (SELECT MIN(c) FROM frq);