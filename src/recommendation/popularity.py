
import pandas as pd
from sqlalchemy import text

from src.database.connection import engine


# SQL query to calculate product popularity
POPULARITY_QUERY = """
SELECT
    oi.product_id,
    p.product_category_name,
    COUNT(*) AS purchase_count,
    COUNT(DISTINCT c.customer_unique_id) AS unique_customers,
    ROUND(SUM(oi.price), 2) AS total_revenue

FROM olist.order_items AS oi

INNER JOIN olist.orders AS o
    ON oi.order_id = o.order_id

INNER JOIN olist.customers AS c
    ON o.customer_id = c.customer_id

INNER JOIN olist.products AS p
    ON oi.product_id = p.product_id

WHERE o.order_status = 'delivered'
  AND c.customer_unique_id IS NOT NULL

GROUP BY
    oi.product_id,
    p.product_category_name

ORDER BY
    unique_customers DESC,
    purchase_count DESC,
    total_revenue DESC;
"""


def get_product_popularity(db_engine=engine):
    """
    Calculate product popularity using delivered-order data.

    Returns:
        pandas.DataFrame: Products ranked by popularity.
    """

    with db_engine.connect() as connection:
        popularity_df = pd.read_sql_query(
            text(POPULARITY_QUERY),
            connection
        )

    if popularity_df.empty:
        return popularity_df

    popularity_df["recommendation_rank"] = range(
        1, len(popularity_df) + 1
    )

    return popularity_df


def get_top_products(top_n=10, db_engine=engine):
    """
    Return the top N popular products.
    """

    if top_n <= 0:
        raise ValueError("top_n must be greater than zero.")

    popularity_df = get_product_popularity(db_engine)

    return popularity_df.head(top_n).copy()


def get_personalized_recommendations(
    customer_unique_id,
    top_n=10,
    db_engine=engine
):
    """
    Recommend popular products that a customer
    has not previously purchased in delivered orders.

    This is a popularity-based fallback, not yet
    a personalized collaborative-filtering model.
    """

    if not customer_unique_id:
        raise ValueError("customer_unique_id is required.")

    if top_n <= 0:
        raise ValueError("top_n must be greater than zero.")

    popularity_df = get_product_popularity(db_engine)

    if popularity_df.empty:
        return popularity_df

    purchased_query = text("""
        SELECT DISTINCT oi.product_id

        FROM olist.orders AS o

        INNER JOIN olist.customers AS c
            ON o.customer_id = c.customer_id

        INNER JOIN olist.order_items AS oi
            ON o.order_id = oi.order_id

        WHERE c.customer_unique_id = :customer_unique_id
          AND o.order_status = 'delivered';
    """)

    with db_engine.connect() as connection:
        customer_exists = connection.execute(
            text("""
                SELECT EXISTS (
                    SELECT 1
                    FROM olist.customers
                    WHERE customer_unique_id = :customer_unique_id
                );
            """),
            {"customer_unique_id": customer_unique_id}
        ).scalar()

        if not customer_exists:
            raise ValueError(
                "Customer not found in the database."
            )

        purchased_products = pd.read_sql_query(
            purchased_query,
            connection,
            params={
                "customer_unique_id": customer_unique_id
            }
        )

    # Exclude products already purchased by this customer
    purchased_ids = set(purchased_products["product_id"])

    recommendations = popularity_df[
        ~popularity_df["product_id"].isin(purchased_ids)
    ].copy()

    return recommendations.head(top_n).reset_index(drop=True)
