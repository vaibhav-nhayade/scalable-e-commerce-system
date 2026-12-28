# Database Design

## 1. Database Overview

| Property | Value |
|---|---|
| Database Name | `scalable_ecommerce` |
| Schema | `olist` |
| Database Engine | PostgreSQL |
| Dataset | Brazilian E-Commerce Public Dataset by Olist |
| Tables | 9 |

The database stores customer, seller, product, order, payment, review, and geolocation information used by the Scalable E-Commerce System.

## 2. Database Tables

The database contains nine tables.

| Table | Primary Key | Purpose |
|---|---|---|
| customers | `customer_id` | Stores customer information |
| sellers | `seller_id` | Stores seller information |
| products | `product_id` | Stores product information and physical attributes |
| orders | `order_id` | Stores customer orders and timestamps |
| order_items | `order_id`, `order_item_id` | Stores individual products within orders |
| payments | `order_id`, `payment_sequential` | Stores payment details for orders |
| geolocation | Not declared | Stores geographic coordinates and location information |
| reviews | `review_id`, `order_id` | Stores customer reviews and review timestamps |
| category_translation | `product_category_name` | Maps Portuguese product categories to English |

## 3. Table Details

### 3.1 customers

Stores customer identification and location information.

- `customer_id` — Primary key.
- `customer_unique_id` — Unique customer identifier across orders.
- `customer_zip_code_prefix` — Postal code prefix.
- `customer_city` — Customer city.
- `customer_state` — Customer state.

### 3.2 sellers

Stores seller identification and location information.

- `seller_id` — Primary key.
- `seller_zip_code_prefix` — Seller postal code prefix.
- `seller_city` — Seller city.
- `seller_state` — Seller state.

### 3.3 products

Stores product information and physical dimensions.

- `product_id` — Primary key.
- `product_category_name` — Product category.
- `product_weight_g` — Product weight in grams.
- `product_length_cm` — Product length in centimetres.
- `product_height_cm` — Product height in centimetres.
- `product_width_cm` — Product width in centimetres.
- `product_name_length` — Product name length.
- `product_description_length` — Product description length.
- `product_photos_qty` — Number of product photos.

The final three columns were added through the database migration.

### 3.4 orders

Stores order information and delivery-related timestamps.

- `order_id` — Primary key.
- `customer_id` — Foreign key referencing customers.
- `order_status` — Current order status.
- `order_purchase_timestamp` — Order purchase timestamp.
- `order_approved_at` — Order approval timestamp.
- `order_delivered_carrier_date` — Carrier handover timestamp.
- `order_delivered_customer_date` — Customer delivery timestamp.
- `order_estimated_delivery_date` — Estimated delivery timestamp.

### 3.5 order_items

Stores individual products associated with customer orders.

- `order_id` — Foreign key referencing orders.
- `order_item_id` — Item sequence within an order.
- `product_id` — Foreign key referencing products.
- `seller_id` — Foreign key referencing sellers.
- `shipping_limit_date` — Shipping deadline.
- `price` — Product price.
- `freight_value` — Shipping freight value.

Composite primary key: `(order_id, order_item_id)`.

### 3.6 payments

Stores payment information associated with orders.

- `order_id` — Foreign key referencing orders.
- `payment_sequential` — Payment sequence number.
- `payment_type` — Payment method.
- `payment_installments` — Number of installments.
- `payment_value` — Payment amount.

Composite primary key: `(order_id, payment_sequential)`.

### 3.7 geolocation

Stores postal-code-based geographic information.

- `geolocation_zip_code_prefix` — Postal code prefix.
- `geolocation_lat` — Latitude.
- `geolocation_lng` — Longitude.
- `geolocation_city` — City.
- `geolocation_state` — State.

No primary key or foreign-key constraint is declared for this table in the current schema.

### 3.8 reviews

Stores customer feedback and review timestamps.

- `review_id` — Review identifier.
- `order_id` — Foreign key referencing orders.
- `review_score` — Customer review score.
- `review_comment_title` — Review title.
- `review_comment_message` — Review message.
- `review_creation_date` — Review creation timestamp.
- `review_answer_timestamp` — Review response timestamp.

Composite primary key: `(review_id, order_id)`.

This composite key allows the same review identifier to appear with different orders while preventing duplicate review-order pairs.

### 3.9 category_translation

Stores translations of product categories.

- `product_category_name` — Primary key containing the original category name.
- `product_category_name_english` — English translation.

## 4. Database Relationships

The following relationships are enforced through foreign keys:

| Parent Table | Child Table | Relationship |
|---|---|---|
| customers | orders | One-to-many |
| orders | order_items | One-to-many |
| products | order_items | One-to-many |
| sellers | order_items | One-to-many |
| orders | payments | One-to-many |
| orders | reviews | One-to-many |

The geolocation and category_translation tables do not currently have declared foreign-key relationships.

## 5. Primary Key Strategy

The database uses two types of primary keys:

**Single-column primary keys**

- customers: `customer_id`
- sellers: `seller_id`
- products: `product_id`
- orders: `order_id`
- category_translation: `product_category_name`

**Composite primary keys**

- order_items: `(order_id, order_item_id)`
- payments: `(order_id, payment_sequential)`
- reviews: `(review_id, order_id)`

The geolocation table currently has no declared primary key.

## 6. Design Principles

- Primary keys provide record identification.
- Foreign keys enforce referential integrity between related tables.
- Composite keys represent records identified by multiple columns.
- Numeric data types are used for product dimensions, prices, and payment values.
- Timestamp columns represent order and delivery events.
- Raw datasets are stored separately from processed datasets.
- Database schema changes are maintained through SQL migration scripts.

## 7. Schema Management

The initial database schema is defined in:

`scripts/create_schema.sql`

Additional tables and columns are introduced through:

`scripts/migrate_schema.sql`

The Python database connection is managed through:

`src/database/connection.py`

Data loading is performed through:

`scripts/load_data.py`

## 8. Future Improvements

Potential database improvements include:

- Adding appropriate indexes based on query workloads.
- Evaluating uniqueness constraints for geolocation records.
- Reviewing additional foreign-key and data-integrity constraints.
- Evaluating database performance using `EXPLAIN ANALYZE`.
- Reviewing database normalization and query efficiency as new modules are developed.
