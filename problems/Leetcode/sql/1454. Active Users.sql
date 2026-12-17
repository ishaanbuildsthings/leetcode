-- Write your PostgreSQL query statement below
WITH days AS (
SELECT DISTINCT id, login_date FROM Logins
)
SELECT DISTINCT a.id, a.name
FROM days d1
JOIN days d2
ON d2.id = d1.id
AND d2.login_date BETWEEN d1.login_date AND d1.login_date+4
JOIN Accounts a ON a.id = d1.id
GROUP BY a.id, a.name, d1.login_date
HAVING COUNT(*) = 5
ORDER BY a.id;