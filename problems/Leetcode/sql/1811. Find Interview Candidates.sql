-- Write your PostgreSQL query statement below
WITH allMedals AS (
SELECT contest_id, gold_medal AS user_id FROM Contests
UNION ALL
SELECT contest_id, silver_medal FROM Contests
UNION ALL
SELECT contest_id, bronze_medal FROM Contests
),
streaks AS (
SELECT DISTINCT m1.user_id
FROM allMedals m1
JOIN allMedals m2
    ON m2.user_id = m1.user_id
    AND m2.contest_id = m1.contest_id + 1
JOIN allMedals m3
    ON m3.user_id = m1.user_id
    AND m3.contest_id = m1.contest_id + 2
),
goldMedals AS (
SELECT gold_medal AS user_id
FROM Contests
GROUP BY gold_medal
HAVING COUNT(*) >= 3
)
SELECT name, mail
FROM Users
WHERE user_id IN (
SELECT user_id FROM streaks
UNION
SELECT user_id FROM goldMedals
);