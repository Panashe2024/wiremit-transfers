
CREATE TABLE customers (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    full_name VARCHAR(100) NOT NULL CHECK (length(trim(full_name)) > 0),
    email VARCHAR(255) NOT NULL UNIQUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE recipients (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    customer_id BIGINT NOT NULL REFERENCES customers(id) ON DELETE RESTRICT,
    full_name VARCHAR(100) NOT NULL CHECK (length(trim(full_name)) > 0),
    phone_number VARCHAR(20) NOT NULL,
    country_code CHAR(2) NOT NULL DEFAULT 'ZW',
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (id, customer_id)
);

CREATE TABLE transfers (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    customer_id BIGINT NOT NULL REFERENCES customers(id) ON DELETE RESTRICT,
    recipient_id BIGINT NOT NULL,
    amount NUMERIC(12,2) NOT NULL CHECK (amount BETWEEN 10.00 AND 1000.00),
    fee NUMERIC(12,2) NOT NULL CHECK (fee >= 0),
    total NUMERIC(12,2) NOT NULL,
    currency CHAR(3) NOT NULL DEFAULT 'USD' CHECK (currency = 'USD'),
    status VARCHAR(10) NOT NULL DEFAULT 'PENDING'
        CHECK (status IN ('PENDING', 'PAID', 'FAILED', 'CANCELLED')),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    CONSTRAINT transfers_total_check CHECK (total = amount + fee),
    CONSTRAINT transfers_recipient_belongs_to_customer
        FOREIGN KEY (recipient_id, customer_id)
        REFERENCES recipients(id, customer_id)
);

CREATE INDEX idx_transfers_customer_created
    ON transfers(customer_id, created_at DESC);

CREATE INDEX idx_transfers_status_created
    ON transfers(status, created_at);
