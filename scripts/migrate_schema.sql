
-- ==========================================
-- Olist database schema migration
-- ==========================================

-- 1. Add missing product columns

ALTER TABLE olist.products
ADD COLUMN IF NOT EXISTS product_name_length INTEGER,
ADD COLUMN IF NOT EXISTS product_description_length INTEGER,
ADD COLUMN IF NOT EXISTS product_photos_qty INTEGER;


-- 2. Create geolocation table

CREATE TABLE IF NOT EXISTS olist.geolocation (
    geolocation_zip_code_prefix VARCHAR(10),
    geolocation_lat NUMERIC,
    geolocation_lng NUMERIC,
    geolocation_city VARCHAR(100),
    geolocation_state VARCHAR(10)
);


-- 3. Create reviews table

CREATE TABLE IF NOT EXISTS olist.reviews (
    review_id VARCHAR(50),
    order_id VARCHAR(50),
    review_score INTEGER,
    review_comment_title TEXT,
    review_comment_message TEXT,
    review_creation_date TIMESTAMP,
    review_answer_timestamp TIMESTAMP,

    PRIMARY KEY (review_id, order_id),

    FOREIGN KEY (order_id)
        REFERENCES olist.orders(order_id)
);


-- 4. Create category translation table

CREATE TABLE IF NOT EXISTS olist.category_translation (
    product_category_name VARCHAR(100) PRIMARY KEY,
    product_category_name_english VARCHAR(100)
);
