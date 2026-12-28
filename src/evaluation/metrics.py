
import numpy as np


def precision_at_k(recommended, relevant, k=10):
    """Calculate Precision@K."""

    if k <= 0:
        raise ValueError("k must be positive.")

    recommended = list(recommended)[:k]
    relevant = set(relevant)

    hits = len(set(recommended) & relevant)

    return hits / k


def recall_at_k(recommended, relevant, k=10):
    """Calculate Recall@K."""

    if k <= 0:
        raise ValueError("k must be positive.")

    relevant = set(relevant)

    if not relevant:
        return 0.0

    recommended = set(list(recommended)[:k])

    hits = len(recommended & relevant)

    return hits / len(relevant)


def ndcg_at_k(recommended, relevant, k=10):
    """Calculate binary-relevance NDCG@K."""

    if k <= 0:
        raise ValueError("k must be positive.")

    relevant = set(relevant)

    if not relevant:
        return 0.0

    recommended = list(recommended)[:k]

    dcg = 0.0

    for rank, product_id in enumerate(recommended, start=1):

        if product_id in relevant:
            dcg += 1.0 / np.log2(rank + 1)

    ideal_hits = min(len(relevant), k)

    idcg = sum(
        1.0 / np.log2(rank + 1)
        for rank in range(1, ideal_hits + 1)
    )

    return dcg / idcg if idcg > 0 else 0.0


def catalog_coverage(all_recommendations, catalog_size):
    """Calculate the fraction of catalog products recommended."""

    if catalog_size <= 0:
        return 0.0

    recommended_products = set()

    for recommendations in all_recommendations:
        recommended_products.update(recommendations)

    return len(recommended_products) / catalog_size
