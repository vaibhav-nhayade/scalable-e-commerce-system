
import pandas as pd
from scipy.sparse import csr_matrix
from sqlalchemy import text

from src.database.connection import engine


INTERACTION_QUERY = """
SELECT
    c.customer_unique_id,
    oi.product_id,
    COUNT(*) AS interaction_strength

FROM olist.order_items AS oi

INNER JOIN olist.orders AS o
    ON oi.order_id = o.order_id

INNER JOIN olist.customers AS c
    ON o.customer_id = c.customer_id

WHERE o.order_status = 'delivered'
  AND c.customer_unique_id IS NOT NULL

GROUP BY
    c.customer_unique_id,
    oi.product_id

ORDER BY
    c.customer_unique_id,
    oi.product_id;
"""


def get_user_item_interactions(db_engine=engine):
    """
    Retrieve aggregated customer-product purchase interactions.

    Each order-item row represents one purchased product unit.
    COUNT(*) calculates the purchase frequency.
    """

    with db_engine.connect() as connection:
        interactions = pd.read_sql_query(
            text(INTERACTION_QUERY),
            connection
        )

    return interactions


def build_user_item_matrix(interactions):
    """
    Build a sparse user-item interaction matrix.

    Rows    = Customers
    Columns = Products
    Values  = Purchase frequency

    Returns:
        matrix: SciPy CSR sparse matrix
        user_mapping: Customer ID to matrix row index
        product_mapping: Product ID to matrix column index
    """

    required_columns = {
        "customer_unique_id",
        "product_id",
        "interaction_strength"
    }

    if not required_columns.issubset(interactions.columns):
        raise ValueError(
            "Interaction DataFrame has missing columns."
        )

    if interactions.empty:
        raise ValueError("No purchase interactions found.")

    if interactions[list(required_columns)].isnull().any().any():
        raise ValueError("Interaction data contains missing values.")

    if (interactions["interaction_strength"] <= 0).any():
        raise ValueError("Interaction strengths must be positive.")

    interactions = interactions.copy()

    user_ids = interactions["customer_unique_id"].unique()
    product_ids = interactions["product_id"].unique()

    user_mapping = {
        user_id: index
        for index, user_id in enumerate(user_ids)
    }

    product_mapping = {
        product_id: index
        for index, product_id in enumerate(product_ids)
    }

    row_indices = interactions["customer_unique_id"].map(
        user_mapping
    ).to_numpy()

    column_indices = interactions["product_id"].map(
        product_mapping
    ).to_numpy()

    values = interactions["interaction_strength"].to_numpy()

    matrix = csr_matrix(
        (values, (row_indices, column_indices)),
        shape=(len(user_ids), len(product_ids))
    )

    return matrix, user_mapping, product_mapping
