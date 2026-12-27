
# Database Design

## Database
scalable_ecommerce

## Schema
olist

## Database Engine
PostgreSQL

## Core Tables

| Table | Primary Key | Purpose |
|---|---|---|
| customers | customer_id | Customer information |
| sellers | seller_id | Seller information |
| products | product_id | Product information |
| orders | order_id | Order information |
| order_items | order_id, order_item_id | Products associated with orders |
| payments | order_id, payment_sequential | Payment information |

## Relationships

- One customer can place multiple orders.
- One order can contain multiple order items.
- One product can appear in multiple order items.
- One seller can be associated with multiple order items.
- One order can have multiple payment records.

## Design Principles

- Primary keys identify records uniquely.
- Foreign keys maintain referential integrity.
- Composite keys identify individual order items and payment records.
- Raw datasets are kept separate from processed datasets.
