-- Get a customer by ID.
SELECT id, full_name, email, created_at
FROM customers
WHERE id = %s;

-- Get a recipient belonging to a customer.
SELECT id, customer_id, full_name, phone_number, country_code
FROM recipients
WHERE id = %s AND customer_id = %s;

-- Get a transfer by ID.
SELECT *
FROM transfers
WHERE id = %s;

-- List transfers for a customer, newest first.
SELECT *
FROM transfers
WHERE customer_id = %s
ORDER BY created_at DESC, id DESC;