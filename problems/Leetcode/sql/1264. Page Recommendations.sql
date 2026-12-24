-- Write your PostgreSQL query statement below
SELECT DISTINCT l.page_id AS recommended_page
FROM (
SELECT user2_id AS friend FROM Friendship WHERE user1_id = 1
UNION
SELECT user1_id FROM Friendship WHERE user2_id = 1
) f
JOIN Likes l ON l.user_id = f.friend
WHERE l.page_id NOT IN (SELECT page_id FROM Likes WHERE user_id = 1);