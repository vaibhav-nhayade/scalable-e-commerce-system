
import pandas as pd
import numpy as np

from sqlalchemy import text

from src.database.connection import engine
from src.recommendation.interaction_matrix import (
    get_user_item_interactions
)
from src.recommendation.collaborative_filtering import (
    get_collaborative_recommendations
)
from src.recommendation.item_similarity import (
    get_item_based_recommendations
)


# Initial hybrid model weights.
POPULARITY_WEIGHT = 0.20
COLLABORATIVE_WEIGHT = 0.40
ITEM_SIMILARITY_WEIGHT = 0.40


POPULARITY_QUERY = """
SELECT
    oi.product_id,
    COUNT(DISTINCT c.customer_unique_id) AS popularity_score
FROM olist.order_items oi
INNER JOIN olist.orders o
    ON oi.order_id = o.order_id
INNER JOIN olist.customers c
    ON o.customer_id = c.customer_id
WHERE o.order_status = 'delivered'
GROUP BY oi.product_id
"""


def _normalize_scores(series):
    """Normalize scores between 0 and 1."""

    maximum = series.max()

    if maximum <= 0:
        return pd.Series(
            np.zeros(len(series)),
            index=series.index,
            dtype=float
        )

    return series.astype(float) / float(maximum)


def get_hybrid_recommendations(
    customer_unique_id,
    top_n=10,
    top_k=20,
    db_engine=engine
):
    """
    Generate personalized recommendations by combining:

    1. Popularity-based recommendations
    2. User-based collaborative filtering
    3. Item-item similarity recommendations
    """

    if not customer_unique_id:
        raise ValueError("Customer ID is required.")

    if top_n <= 0 or top_k <= 0:
        raise ValueError("top_n and top_k must be positive.")

    # Retrieve interaction data and validate customer.
    interactions = get_user_item_interactions(db_engine)

    if interactions.empty:
        return pd.DataFrame()

    customer_interactions = interactions[
        interactions["customer_unique_id"] == customer_unique_id
    ]

    if customer_interactions.empty:
        raise ValueError(
            "Customer not found in delivered purchase interactions."
        )

    # Exclude products already purchased.
    purchased_products = set(
        customer_interactions["product_id"].tolist()
    )

    # --------------------------------------------------
    # 1. Popularity-based recommendations
    # --------------------------------------------------

    with db_engine.connect() as connection:
        popularity = pd.read_sql_query(
            text(POPULARITY_QUERY),
            connection
        )

    popularity = popularity[
        ~popularity["product_id"].isin(purchased_products)
    ].copy()

    popularity = popularity.rename(
        columns={
            "popularity_score": "popularity_raw"
        }
    )

    popularity["popularity_score"] = _normalize_scores(
        popularity["popularity_raw"]
    )

    # --------------------------------------------------
    # 2. User-based collaborative filtering
    # --------------------------------------------------

    collaborative = get_collaborative_recommendations(
        customer_unique_id=customer_unique_id,
        top_n=top_n * 5,
        top_k=top_k,
        db_engine=db_engine
    )

    if not collaborative.empty:
        collaborative = collaborative[
            ["product_id", "recommendation_score"]
        ].copy()

        collaborative = collaborative.rename(
            columns={
                "recommendation_score": "collaborative_raw"
            }
        )

        collaborative["collaborative_score"] = (
            _normalize_scores(collaborative["collaborative_raw"])
        )
    else:
        collaborative = pd.DataFrame(
            columns=[
                "product_id",
                "collaborative_raw",
                "collaborative_score"
            ]
        )

    # --------------------------------------------------
    # 3. Item-item similarity
    # --------------------------------------------------

    item_based = get_item_based_recommendations(
        customer_unique_id=customer_unique_id,
        top_n=top_n * 5,
        db_engine=db_engine
    )

    if not item_based.empty:
        item_based = item_based[
            ["product_id", "recommendation_score"]
        ].copy()

        item_based = item_based.rename(
            columns={
                "recommendation_score": "item_similarity_raw"
            }
        )

        item_based["item_similarity_score"] = (
            _normalize_scores(item_based["item_similarity_raw"])
        )
    else:
        item_based = pd.DataFrame(
            columns=[
                "product_id",
                "item_similarity_raw",
                "item_similarity_score"
            ]
        )

    # --------------------------------------------------
    # 4. Combine recommendation sources
    # --------------------------------------------------

    hybrid = popularity[
        ["product_id", "popularity_raw", "popularity_score"]
    ].copy()

    hybrid = hybrid.merge(
        collaborative[
            ["product_id", "collaborative_raw",
             "collaborative_score"]
        ],
        on="product_id",
        how="outer"
    )

    hybrid = hybrid.merge(
        item_based[
            ["product_id", "item_similarity_raw",
             "item_similarity_score"]
        ],
        on="product_id",
        how="outer"
    )

    score_columns = [
        "popularity_score",
        "collaborative_score",
        "item_similarity_score"
    ]

    hybrid[score_columns] = hybrid[score_columns].fillna(0)

    # --------------------------------------------------
    # 5. Weighted hybrid score
    # --------------------------------------------------
    
    raw_score_columns = [
    "popularity_raw",
    "collaborative_raw",
    "item_similarity_raw"
]

    hybrid[raw_score_columns] = (
    hybrid[raw_score_columns].fillna(0)
    )
    
    hybrid["hybrid_score"] = (
        POPULARITY_WEIGHT * hybrid["popularity_score"]
        + COLLABORATIVE_WEIGHT * hybrid["collaborative_score"]
        + ITEM_SIMILARITY_WEIGHT * hybrid["item_similarity_score"]
    )

    # Exclude previously purchased products again.
    hybrid = hybrid[
        ~hybrid["product_id"].isin(purchased_products)
    ]

    # Rank the final recommendations.
    hybrid = hybrid.sort_values(
        by="hybrid_score",
        ascending=False
    ).head(top_n).copy()

    hybrid.insert(
        0,
        "recommendation_rank",
        range(1, len(hybrid) + 1)
    )

    return hybrid.reset_index(drop=True)
