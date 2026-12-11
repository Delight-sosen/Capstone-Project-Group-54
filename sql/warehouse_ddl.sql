-- Schema Setup
CREATE SCHEMA IF NOT EXISTS staging;
CREATE SCHEMA IF NOT EXISTS analytics;

-- ETL Watermark Tracker
CREATE TABLE IF NOT EXISTS staging.etl_watermarks (
    table_name TEXT PRIMARY KEY,
    last_watermark TIMESTAMPTZ,
    updated_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);

-- Staging Tables (Raw Landing)
-- Note: All tables include source columns + extracted_at for lineage
-- Data types match source PostgreSQL shop schema

CREATE TABLE IF NOT EXISTS staging.customers (
    customer_id BIGINT PRIMARY KEY,
    first_name TEXT NOT NULL,
    last_name TEXT NOT NULL,
    email TEXT,
    phone TEXT,
    signup_date DATE,
    is_active BOOLEAN,
    created_at TIMESTAMPTZ,
    updated_at TIMESTAMPTZ,
    extracted_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS staging.addresses (
    address_id BIGINT PRIMARY KEY,
    customer_id BIGINT,
    address_type TEXT,
    address_line TEXT,
    city TEXT,
    state TEXT,
    country TEXT,
    postal_code TEXT,
    is_default BOOLEAN,
    is_primary BOOLEAN,
    created_at TIMESTAMPTZ,
    updated_at TIMESTAMPTZ,
    extracted_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS staging.orders (
    order_id BIGINT PRIMARY KEY,
    customer_id BIGINT,
    shipping_address_id BIGINT,
    order_date TIMESTAMPTZ,
    status TEXT,
    total_amount NUMERIC(15, 2),
    created_at TIMESTAMPTZ,
    updated_at TIMESTAMPTZ,
    extracted_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS staging.products (
    product_id BIGINT PRIMARY KEY,
    category_id INTEGER,
    sku TEXT,
    product_name TEXT,
    unit_price NUMERIC(15, 2),
    cost_price NUMERIC(15, 2),
    is_active BOOLEAN,
    created_at TIMESTAMPTZ,
    updated_at TIMESTAMPTZ,
    extracted_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS staging.order_items (
    order_item_id BIGINT PRIMARY KEY,
    order_id BIGINT,
    product_id BIGINT,
    quantity INTEGER,
    unit_price NUMERIC(15, 2),
    discount_pct NUMERIC(5, 2),
    created_at TIMESTAMPTZ,
    updated_at TIMESTAMPTZ,
    extracted_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS staging.payments (
    payment_id BIGINT PRIMARY KEY,
    order_id BIGINT,
    payment_method TEXT,
    payment_status TEXT,
    amount NUMERIC(15, 2),
    transaction_ref TEXT,
    paid_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ,
    updated_at TIMESTAMPTZ,
    extracted_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);
