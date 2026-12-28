
import numpy as np
import pandas as pd

from scipy.sparse import diags

from src.database.connection import engine
from src.recommendation.interaction_matrix import (
    get_user_item_interactions,
    build_user_item_matrix
)


def _build_normalized_item_matrix(user_item_matrix):
    """Create an L2-normalized item-user matrix."""

    item_user_matrix = user_item_matrix.T.tocsr()

    item_norms = np.sqrt(
        item_user_matrix.multiply(item_user_matrix)
        .sum(axis=1).A1
    )

    inverse_norms = np.zeros_like(item_norms, dtype=float)

    nonzero_items = item_norms > 0
    inverse_norms[nonzero_items] = (
        1.0 / item_norms[nonzero_items]
    )

    normalized_item_matrix = (
        diags(inverse_norms) @ item_user_matrix
    ).tocsr()

    return item_user_matrix, normalized_item_matrix


def get_similar_products(
    product_id,
    top_n=10,
    db_engine=engine
):
    """Find products similar to a selected product."""

    if not product_id:
        raise ValueError("Product ID is required.")

    if top_n <= 0:
        raise ValueError("top_n must be positive.")

    interactions = get_user_item_interactions(db_engine)

    if interactions.empty:
        return pd.DataFrame()

    matrix, _, product_mapping = build_user_item_matrix(
        interactions
    )

    if product_id not in product_mapping:
        raise ValueError(
            "Product not found in delivered purchase interactions."
        )

    item_user_matrix, normalized_item_matrix = (
        _build_normalized_item_matrix(matrix)
    )

    target_index = product_mapping[product_id]
    target_vector = normalized_item_matrix[target_index]

    similarity_scores = (
        normalized_item_matrix @ target_vector.T
    ).toarray().ravel()

    similarity_scores[target_index] = 0

    similar_indices = np.argsort(similarity_scores)[::-1]
    similar_indices = [
        index for index in similar_indices
        if similarity_scores[index] > 0
    ][:top_n]

    if not similar_indices:
        return pd.DataFrame(
            columns=[
                "recommendation_rank",
                "product_id",
                "similarity_score",
                "common_customers"
            ]
        )

    target_customers = item_user_matrix[target_index]
    similar_matrix = item_user_matrix[similar_indices]

    common_customers = (
        similar_matrix.multiply(target_customers)
        .getnnz(axis=1)
    )

    reverse_mapping = {
        index: product
        for product, index in product_mapping.items()
    }

    recommendations = pd.DataFrame({
        "product_id": [
            reverse_mapping[index]
            for index in similar_indices
        ],
        "similarity_score": [
            float(similarity_scores[index])
            for index in similar_indices
        ],
        "common_customers": common_customers
    })

    recommendations.insert(
        0,
        "recommendation_rank",
        range(1, len(recommendations) + 1)
    )

    return recommendations


def get_item_based_recommendations(
    customer_unique_id,
    top_n=10,
    db_engine=engine
):
    """Generate recommendations using item-item cosine similarity."""

    if not customer_unique_id:
        raise ValueError("Customer ID is required.")

    if top_n <= 0:
        raise ValueError("top_n must be positive.")

    interactions = get_user_item_interactions(db_engine)

    if interactions.empty:
        return pd.DataFrame()

    matrix, user_mapping, product_mapping = (
        build_user_item_matrix(interactions)
    )

    if customer_unique_id not in user_mapping:
        raise ValueError(
            "Customer not found in delivered purchase interactions."
        )

    target_user_index = user_mapping[customer_unique_id]

    purchased_indices = matrix[target_user_index].indices

    if len(purchased_indices) == 0:
        return pd.DataFrame()

    item_user_matrix, normalized_item_matrix = (
        _build_normalized_item_matrix(matrix)
    )

    # Calculate similarities between every item and
    # every product purchased by the target customer.
    purchased_vectors = normalized_item_matrix[purchased_indices]

    similarity_matrix = (
        normalized_item_matrix @ purchased_vectors.T
    ).tocsr()

    # Sum similarity contributions from purchased products.
    scores = np.asarray(
        similarity_matrix.sum(axis=1)
    ).ravel()

    # Exclude already purchased products.
    scores[purchased_indices] = 0

    candidate_indices = np.flatnonzero(scores > 0)

    if len(candidate_indices) == 0:
        return pd.DataFrame(
            columns=[
                "recommendation_rank",
                "product_id",
                "recommendation_score",
                "supporting_customers"
            ]
        )

    # Supporting customers: count customers who bought
    # each candidate product and at least one purchased item.
    purchased_customer_vectors = item_user_matrix[
        purchased_indices
    ]

    supporting_counts = []

    for candidate_index in candidate_indices:
        candidate_customers = item_user_matrix[candidate_index]

        supporting = (
            candidate_customers.multiply(
                purchased_customer_vectors.sum(axis=0)
            )
        ).getnnz()

        supporting_counts.append(int(supporting))

    ranked_order = np.argsort(
        scores[candidate_indices]
    )[::-1]

    recommended_indices = candidate_indices[
        ranked_order[:top_n]
    ]

    reverse_mapping = {
        index: product
        for product, index in product_mapping.items()
    }

    support_mapping = dict(
        zip(candidate_indices, supporting_counts)
    )

    recommendations = pd.DataFrame({
        "product_id": [
            reverse_mapping[index]
            for index in recommended_indices
        ],
        "recommendation_score": [
            float(scores[index])
            for index in recommended_indices
        ],
        "supporting_customers": [
            support_mapping[index]
            for index in recommended_indices
        ]
    })

    recommendations.insert(
        0,
        "recommendation_rank",
        range(1, len(recommendations) + 1)
    )

    return recommendations
