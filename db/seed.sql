
INSERT INTO customers (full_name, email)
VALUES
    ('John Doe', 'john@example.com'),
    ('Jane Smith', 'jane@example.com')
ON CONFLICT (email) DO NOTHING;

INSERT INTO recipients (customer_id, full_name, phone_number, country_code)
SELECT id, 'Mary Doe', '+263771234567', 'ZW'
FROM customers
WHERE email = 'john@example.com'
ON CONFLICT DO NOTHING;

INSERT INTO recipients (customer_id, full_name, phone_number, country_code)
SELECT id, 'Peter Smith', '+263772345678', 'ZW'
FROM customers
WHERE email = 'jane@example.com'
ON CONFLICT DO NOTHING;
