-- Write your PostgreSQL query statement below
WITH tot AS (
SELECT
CASE
WHEN EXTRACT(MONTH FROM s.sale_date) IN (3, 4, 5)  THEN 'Spring'
WHEN EXTRACT(MONTH FROM s.sale_date) IN (6, 7, 8)  THEN 'Summer'
WHEN EXTRACT(MONTH FROM s.sale_date) IN (1, 2, 12) THEN 'Winter'
ELSE 'Fall'
END AS season,
p.category,
SUM(s.quantity) AS total_quantity,
SUM(s.quantity * s.price) AS total_revenue
FROM sales s
JOIN products p ON p.product_id = s.product_id
GROUP BY season, p.category
)
SELECT DISTINCT ON (season)
season, category, total_quantity, total_revenue
FROM tot
ORDER BY season, total_quantity DESC, total_revenue DESC, category;