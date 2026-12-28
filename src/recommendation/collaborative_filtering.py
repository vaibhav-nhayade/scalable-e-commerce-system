
import numpy as np
import pandas as pd

from scipy.sparse import csr_matrix, diags

from src.database.connection import engine


INTERACTION_QUERY = """
SELECT
    c.customer_unique_id,
    oi.product_id,
    p.product_category_name,
    COUNT(*) AS interaction_strength

FROM olist.order_items AS oi

INNER JOIN olist.orders AS o
    ON oi.order_id = o.order_id

INNER JOIN olist.customers AS c
    ON o.customer_id = c.customer_id

INNER JOIN olist.products AS p
    ON oi.product_id = p.product_id

WHERE o.order_status = 'delivered'
  AND c.customer_unique_id IS NOT NULL
  AND p.product_category_name IS NOT NULL

GROUP BY
    c.customer_unique_id,
    oi.product_id,
    p.product_category_name

ORDER BY
    c.customer_unique_id,
    oi.product_id;
"""


def get_collaborative_recommendations(
    customer_unique_id,
    top_n=10,
    top_k=20,
    db_engine=engine
):
    """
    Category-aware user-based collaborative filtering.

    Customers are compared using their product-category
    purchase preferences. Products purchased by similar
    customers are then recommended.
    """

    if not customer_unique_id:
        raise ValueError("Customer ID is required.")

    if top_n <= 0 or top_k <= 0:
        raise ValueError("top_n and top_k must be positive.")

    # Step 1: Retrieve customer-product-category interactions.
    with db_engine.connect() as connection:
        interactions = pd.read_sql_query(
            INTERACTION_QUERY,
            connection
        )

    if interactions.empty:
        return pd.DataFrame()

    # Step 2: Create customer and category mappings.
    user_ids = interactions[
        "customer_unique_id"
    ].unique()

    category_ids = interactions[
        "product_category_name"
    ].unique()

    product_ids = interactions[
        "product_id"
    ].unique()

    user_mapping = {
        user_id: index
        for index, user_id in enumerate(user_ids)
    }

    category_mapping = {
        category_id: index
        for index, category_id in enumerate(category_ids)
    }

    product_mapping = {
        product_id: index
        for index, product_id in enumerate(product_ids)
    }

    if customer_unique_id not in user_mapping:
        raise ValueError(
            "Customer not found in delivered purchase interactions."
        )

    # Step 3: Build customer-category interaction matrix.
    category_rows = interactions[
        "customer_unique_id"
    ].map(user_mapping).to_numpy()

    category_columns = interactions[
        "product_category_name"
    ].map(category_mapping).to_numpy()

    category_values = interactions[
        "interaction_strength"
    ].to_numpy()

    category_matrix = csr_matrix(
        (
            category_values,
            (category_rows, category_columns)
        ),
        shape=(len(user_ids), len(category_ids))
    )

    # Step 4: Normalize category vectors.
    row_norms = np.sqrt(
        category_matrix.multiply(category_matrix)
        .sum(axis=1).A1
    )

    inverse_norms = np.zeros_like(
        row_norms,
        dtype=float
    )

    nonzero_rows = row_norms > 0

    inverse_norms[nonzero_rows] = (
        1.0 / row_norms[nonzero_rows]
    )

    normalized_matrix = (
        diags(inverse_norms) @ category_matrix
    )

    # Step 5: Calculate category-based cosine similarity.
    target_index = user_mapping[customer_unique_id]

    target_vector = normalized_matrix[target_index]

    similarity_scores = (
        normalized_matrix @ target_vector.T
    ).toarray().ravel()

    similarity_scores[target_index] = 0

    # Step 6: Select the top-K similar customers.
    candidate_indices = np.argsort(
        similarity_scores
    )[::-1]

    similar_users = [
        index
        for index in candidate_indices
        if similarity_scores[index] > 0
    ][:top_k]

    if not similar_users:
        return pd.DataFrame(
            columns=[
                "recommendation_rank",
                "product_id",
                "recommendation_score",
                "supporting_customers"
            ]
        )

    # Step 7: Build customer-product interaction matrix.
    product_rows = interactions[
        "customer_unique_id"
    ].map(user_mapping).to_numpy()

    product_columns = interactions[
        "product_id"
    ].map(product_mapping).to_numpy()

    product_values = interactions[
        "interaction_strength"
    ].to_numpy()

    product_matrix = csr_matrix(
        (
            product_values,
            (product_rows, product_columns)
        ),
        shape=(len(user_ids), len(product_ids))
    )

    # Step 8: Calculate similarity-weighted product scores.
    neighbor_matrix = product_matrix[similar_users]

    neighbor_weights = similarity_scores[similar_users]

    weighted_scores = (
        neighbor_matrix.T @ neighbor_weights
    ).ravel()

    # Step 9: Exclude products already purchased.
    purchased_indices = product_matrix[
        target_index
    ].indices

    weighted_scores[purchased_indices] = 0

    # Step 10: Rank recommended products.
    recommended_indices = np.argsort(
        weighted_scores
    )[::-1]

    recommended_indices = [
        index
        for index in recommended_indices
        if weighted_scores[index] > 0
    ][:top_n]

    if not recommended_indices:
        return pd.DataFrame(
            columns=[
                "recommendation_rank",
                "product_id",
                "recommendation_score",
                "supporting_customers"
            ]
        )

    reverse_product_mapping = {
        index: product_id
        for product_id, index in product_mapping.items()
    }

    supporting_counts = (
        (neighbor_matrix > 0).sum(axis=0).A1
    )

    # Step 11: Prepare final recommendations.
    recommendations = pd.DataFrame({
        "product_id": [
            reverse_product_mapping[index]
            for index in recommended_indices
        ],
        "recommendation_score": [
            float(weighted_scores[index])
            for index in recommended_indices
        ],
        "supporting_customers": [
            int(supporting_counts[index])
            for index in recommended_indices
        ]
    })

    recommendations.insert(
        0,
        "recommendation_rank",
        range(1, len(recommendations) + 1)
    )

    return recommendations
