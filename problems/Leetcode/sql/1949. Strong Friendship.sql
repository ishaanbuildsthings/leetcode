-- Write your PostgreSQL query statement below
WITH friends AS (
SELECT user1_id AS a, user2_id AS f
FROM Friendship
UNION ALL
SELECT user2_id AS a, user1_id AS f
FROM Friendship
)

SELECT
pair.user1_id,
pair.user2_id,
COUNT(*) AS common_friend
FROM Friendship AS pair
JOIN friends AS first_friends
ON first_friends.a = pair.user1_id
JOIN friends AS second_friends
ON second_friends.a = pair.user2_id
AND second_friends.f = first_friends.f
GROUP BY pair.user1_id, pair.user2_id
HAVING COUNT(*) >= 3;