-- Write your PostgreSQL query statement below
SELECT
i.invoice_id,
c.customer_name,
i.price,
COUNT(co.contact_email) AS contacts_cnt,
COUNT(c2.email) AS trusted_contacts_cnt
FROM Invoices i
JOIN Customers c
ON c.customer_id = i.user_id
LEFT JOIN Contacts co
ON co.user_id = i.user_id
LEFT JOIN Customers c2
ON c2.email = co.contact_email
GROUP BY i.invoice_id, c.customer_name, i.price ORDER BY i.invoice_id;