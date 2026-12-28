
import numpy as np
import pandas as pd

from pathlib import Path
from scipy.sparse import csr_matrix, diags
from sqlalchemy import text

from src.database.connection import engine

from src.evaluation.metrics import (
    precision_at_k,
    recall_at_k,
    ndcg_at_k,
    catalog_coverage
)


PURCHASE_QUERY = """
SELECT
    c.customer_unique_id,
    oi.product_id,
    o.order_id,
    o.order_purchase_timestamp

FROM olist.order_items oi

INNER JOIN olist.orders o
    ON oi.order_id = o.order_id

INNER JOIN olist.customers c
    ON o.customer_id = c.customer_id

WHERE o.order_status = 'delivered'
  AND c.customer_unique_id IS NOT NULL

ORDER BY o.order_purchase_timestamp;
"""


POPULARITY_WEIGHT = 0.20
COLLABORATIVE_WEIGHT = 0.40
ITEM_SIMILARITY_WEIGHT = 0.40


def load_purchase_data(db_engine=engine):
    """Load delivered purchase interactions."""

    with db_engine.connect() as connection:
        data = pd.read_sql_query(
            text(PURCHASE_QUERY),
            connection
        )

    if data.empty:
        raise ValueError("No delivered purchase data found.")

    data["order_purchase_timestamp"] = pd.to_datetime(
        data["order_purchase_timestamp"]
    )

    return data


def temporal_train_test_split(data):
    """
    Split purchases chronologically.

    Uses the 80th percentile of unique order timestamps.
    Avoids Unix timestamp conversion to prevent datetime
    resolution errors.
    """

    order_dates = (
        data[
            ["order_id", "order_purchase_timestamp"]
        ]
        .drop_duplicates(subset=["order_id"])
        .sort_values("order_purchase_timestamp")
        ["order_purchase_timestamp"]
        .reset_index(drop=True)
    )

    if order_dates.empty:
        raise ValueError("No order timestamps available.")

    cutoff_index = int(
        np.floor(0.80 * (len(order_dates) - 1))
    )

    cutoff = order_dates.iloc[cutoff_index]

    train = data[
        data["order_purchase_timestamp"] <= cutoff
    ].copy()

    test = data[
        data["order_purchase_timestamp"] > cutoff
    ].copy()

    if train.empty or test.empty:
        raise ValueError(
            "Temporal split produced an empty training "
            "or testing dataset."
        )

    return train, test, cutoff


def prepare_interactions(train):
    """Aggregate training records by customer and product."""

    interactions = (
        train.groupby(
            ["customer_unique_id", "product_id"],
            as_index=False
        )
        .size()
        .rename(columns={"size": "interaction_strength"})
    )

    return interactions


def build_training_matrix(interactions):
    """Build a sparse user-item matrix using training data only."""

    user_ids = interactions[
        "customer_unique_id"
    ].drop_duplicates().tolist()

    product_ids = interactions[
        "product_id"
    ].drop_duplicates().tolist()

    user_mapping = {
        user_id: index
        for index, user_id in enumerate(user_ids)
    }

    product_mapping = {
        product_id: index
        for index, product_id in enumerate(product_ids)
    }

    rows = interactions[
        "customer_unique_id"
    ].map(user_mapping).to_numpy()

    columns = interactions[
        "product_id"
    ].map(product_mapping).to_numpy()

    values = interactions[
        "interaction_strength"
    ].to_numpy(dtype=float)

    matrix = csr_matrix(
        (values, (rows, columns)),
        shape=(len(user_ids), len(product_ids))
    )

    return matrix, user_mapping, product_mapping


def normalize_scores(scores):
    """Normalize a score vector to the range 0 to 1."""

    scores = np.asarray(scores, dtype=float)

    maximum = scores.max() if len(scores) else 0.0

    if maximum <= 0:
        return np.zeros_like(scores)

    return scores / maximum


def get_popularity_scores(matrix):
    """Calculate popularity from training interactions."""

    popularity = np.asarray(
        (matrix > 0).sum(axis=0)
    ).ravel().astype(float)

    return normalize_scores(popularity)


def get_user_based_scores(
    matrix,
    target_user_index,
    top_k=20
):
    """Generate user-based collaborative filtering scores."""

    row_norms = np.sqrt(
        matrix.multiply(matrix).sum(axis=1).A1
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
        diags(inverse_norms) @ matrix
    ).tocsr()

    target_vector = normalized_matrix[
        target_user_index
    ]

    similarities = (
        normalized_matrix @ target_vector.T
    ).toarray().ravel()

    similarities[target_user_index] = 0

    candidate_indices = np.argsort(
        similarities
    )[::-1]

    similar_users = [
        index
        for index in candidate_indices
        if similarities[index] > 0
    ][:top_k]

    if not similar_users:
        return np.zeros(matrix.shape[1])

    neighbor_matrix = matrix[similar_users]

    neighbor_weights = similarities[similar_users]

    scores = np.asarray(
        neighbor_matrix.T @ neighbor_weights
    ).ravel()

    return normalize_scores(scores)


def get_item_based_scores(
    matrix,
    target_user_index
):
    """Generate item-item collaborative filtering scores."""

    item_user_matrix = matrix.T.tocsr()

    item_norms = np.sqrt(
        item_user_matrix.multiply(item_user_matrix)
        .sum(axis=1).A1
    )

    inverse_norms = np.zeros_like(
        item_norms,
        dtype=float
    )

    nonzero_items = item_norms > 0

    inverse_norms[nonzero_items] = (
        1.0 / item_norms[nonzero_items]
    )

    normalized_items = (
        diags(inverse_norms) @ item_user_matrix
    ).tocsr()

    purchased_indices = matrix[
        target_user_index
    ].indices

    if len(purchased_indices) == 0:
        return np.zeros(matrix.shape[1])

    purchased_vectors = normalized_items[
        purchased_indices
    ]

    similarities = (
        normalized_items @ purchased_vectors.T
    )

    scores = np.asarray(
        similarities.sum(axis=1)
    ).ravel()

    return normalize_scores(scores)


def get_hybrid_scores(
    popularity_scores,
    collaborative_scores,
    item_scores
):
    """Combine three normalized recommendation score vectors."""

    return (
        POPULARITY_WEIGHT * popularity_scores
        + COLLABORATIVE_WEIGHT * collaborative_scores
        + ITEM_SIMILARITY_WEIGHT * item_scores
    )


def get_top_recommendations(
    scores,
    purchased_indices,
    reverse_product_mapping,
    top_n=10
):
    """Rank products while excluding previous purchases."""

    scores = np.asarray(scores, dtype=float).copy()

    scores[purchased_indices] = 0

    candidate_indices = np.flatnonzero(scores > 0)

    if len(candidate_indices) == 0:
        return []

    ranked_indices = candidate_indices[
        np.argsort(scores[candidate_indices])[::-1]
    ][:top_n]

    return [
        reverse_product_mapping[index]
        for index in ranked_indices
    ]


def evaluate_recommenders(
    top_n=10,
    top_k=20,
    db_engine=engine
):
    """Evaluate four recommendation models without data leakage."""

    print("\nLOADING PURCHASE DATA")
    print("-" * 65)

    data = load_purchase_data(db_engine)

    print(f"Delivered purchase records: {len(data):,}")

    train, test, cutoff = temporal_train_test_split(data)

    print(f"Evaluation cutoff: {cutoff}")
    print(f"Training records: {len(train):,}")
    print(f"Testing records: {len(test):,}")

    train_interactions = prepare_interactions(train)

    matrix, user_mapping, product_mapping = (
        build_training_matrix(train_interactions)
    )

    reverse_product_mapping = {
        index: product_id
        for product_id, index in product_mapping.items()
    }

    train_products = set(product_mapping.keys())

    # Build the test ground truth.
    test_products = (
        test.groupby("customer_unique_id")["product_id"]
        .apply(set)
        .to_dict()
    )

    train_products_by_customer = (
        train_interactions.groupby("customer_unique_id")[
            "product_id"
        ]
        .apply(set)
        .to_dict()
    )

    # Keep customers with training history and
    # at least one previously unseen test product.
    evaluation_users = {}

    for customer_id, actual_products in test_products.items():

        if customer_id not in user_mapping:
            continue

        previously_purchased = train_products_by_customer.get(
            customer_id,
            set()
        )

        relevant_products = (
            actual_products - previously_purchased
        )

        # Evaluate only products present in the training catalog.
        relevant_products = (
            relevant_products & train_products
        )

        if relevant_products:
            evaluation_users[customer_id] = relevant_products

    if not evaluation_users:
        raise ValueError(
            "No eligible evaluation customers with "
            "unseen test products in the training catalog."
        )

    print(
        f"Eligible evaluation customers: "
        f"{len(evaluation_users):,}"
    )

    print(
        f"Training catalog size: {len(train_products):,}"
    )

    popularity_scores = get_popularity_scores(matrix)

    model_names = [
        "Popularity",
        "User-based CF",
        "Item-item CF",
        "Hybrid"
    ]

    metric_results = {
        name: {
            "precision": [],
            "recall": [],
            "ndcg": [],
            "recommendations": []
        }
        for name in model_names
    }

    print("\nEVALUATING RECOMMENDATION MODELS")
    print("-" * 65)

    total_users = len(evaluation_users)

    for position, (customer_id, relevant_products) in enumerate(
        evaluation_users.items(),
        start=1
    ):

        user_index = user_mapping[customer_id]

        purchased_indices = matrix[
            user_index
        ].indices

        collaborative_scores = get_user_based_scores(
            matrix,
            user_index,
            top_k=top_k
        )

        item_scores = get_item_based_scores(
            matrix,
            user_index
        )

        hybrid_scores = get_hybrid_scores(
            popularity_scores,
            collaborative_scores,
            item_scores
        )

        model_scores = {
            "Popularity": popularity_scores,
            "User-based CF": collaborative_scores,
            "Item-item CF": item_scores,
            "Hybrid": hybrid_scores
        }

        for model_name, scores in model_scores.items():

            recommendations = get_top_recommendations(
                scores,
                purchased_indices,
                reverse_product_mapping,
                top_n=top_n
            )

            results = metric_results[model_name]

            results["recommendations"].append(
                recommendations
            )

            results["precision"].append(
                precision_at_k(
                    recommendations,
                    relevant_products,
                    top_n
                )
            )

            results["recall"].append(
                recall_at_k(
                    recommendations,
                    relevant_products,
                    top_n
                )
            )

            results["ndcg"].append(
                ndcg_at_k(
                    recommendations,
                    relevant_products,
                    top_n
                )
            )

        if position % 50 == 0 or position == total_users:
            print(
                f"Evaluated {position:,}/{total_users:,} customers"
            )

    # Aggregate metrics.
    summary = []

    for model_name in model_names:

        results = metric_results[model_name]

        summary.append({
            "model": model_name,
            "evaluated_customers": total_users,
            f"precision@{top_n}": np.mean(
                results["precision"]
            ),
            f"recall@{top_n}": np.mean(
                results["recall"]
            ),
            f"ndcg@{top_n}": np.mean(
                results["ndcg"]
            ),
            "catalog_coverage": catalog_coverage(
                results["recommendations"],
                len(train_products)
            )
        })

    results_df = pd.DataFrame(summary)

    results_df = results_df.sort_values(
        by=f"ndcg@{top_n}",
        ascending=False
    ).reset_index(drop=True)

    # Save evaluation results.
    report_directory = Path("reports")

    report_directory.mkdir(
        parents=True,
        exist_ok=True
    )

    report_path = (
        report_directory / "recommendation_evaluation.csv"
    )

    results_df.to_csv(
        report_path,
        index=False
    )

    print("\nRECOMMENDATION MODEL COMPARISON")
    print("=" * 100)

    print(
        results_df.to_string(
            index=False,
            float_format=lambda value: f"{value:.6f}"
        )
    )

    print("\nEVALUATION COMPLETED")
    print(f"Report saved to: {report_path}")

    return results_df
