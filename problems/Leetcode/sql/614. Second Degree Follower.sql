-- Write your PostgreSQL query statement below
SELECT
followee AS follower,
COUNT(*) AS num
FROM Follow
WHERE followee IN (SELECT follower FROM Follow)
GROUP BY followee
ORDER BY followee;