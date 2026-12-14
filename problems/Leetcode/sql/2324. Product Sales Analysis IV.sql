-- Write your PostgreSQL query statement below
WITH spend AS (
SELECT s.user_id, s.product_id, SUM(s.quantity * p.price) AS tot
FROM Sales s
JOIN Product p ON p.product_id = s.product_id
GROUP BY s.user_id, s.product_id
)
SELECT user_id, product_id
FROM spend
WHERE (user_id, tot) IN (
SELECT user_id, MAX(tot)
FROM spend
GROUP BY user_id
);