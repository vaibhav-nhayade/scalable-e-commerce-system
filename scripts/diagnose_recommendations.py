import numpy as np
import pandas as pd

from src.evaluation.evaluate_recommenders import (
    load_purchase_data,
    temporal_train_test_split,
    prepare_interactions,
    build_training_matrix,
    get_popularity_scores,
    get_user_based_scores,
    get_item_based_scores,
    get_hybrid_scores,
    get_top_recommendations
)


def main():

    print("\nRECOMMENDATION SYSTEM DIAGNOSTIC AUDIT")
    print("=" * 75)

    # 1. Load and split data
    data = load_purchase_data()

    train, test, cutoff = temporal_train_test_split(data)

    print(f"\nEvaluation cutoff: {cutoff}")
    print(f"Training records: {len(train):,}")
    print(f"Testing records: {len(test):,}")

    # 2. Build training matrix
    interactions = prepare_interactions(train)

    matrix, user_mapping, product_mapping = (
        build_training_matrix(interactions)
    )

    reverse_product_mapping = {
        index: product_id
        for product_id, index in product_mapping.items()
    }

    train_products = set(product_mapping.keys())

    train_products_by_customer = (
        interactions.groupby("customer_unique_id")["product_id"]
        .apply(set)
        .to_dict()
    )

    test_products_by_customer = (
        test.groupby("customer_unique_id")["product_id"]
        .apply(set)
        .to_dict()
    )

    # 3. Identify eligible customers
    evaluation_users = {}

    for customer_id, actual_products in test_products_by_customer.items():

        if customer_id not in user_mapping:
            continue

        previous = train_products_by_customer.get(
            customer_id, set()
        )

        relevant = (
            actual_products - previous
        ) & train_products

        if relevant:
            evaluation_users[customer_id] = relevant

    print(f"\nEligible customers: {len(evaluation_users):,}")

    # 4. Model scores
    popularity_scores = get_popularity_scores(matrix)

    model_hits = {
        "Popularity": 0,
        "User-based CF": 0,
        "Item-item CF": 0,
        "Hybrid": 0
    }

    recommendation_counts = {
        name: [] for name in model_hits
    }

    relevant_counts = []
    history_counts = []
    positive_user_candidates = []
    positive_item_candidates = []

    example_rows = []

    for customer_id, relevant_products in evaluation_users.items():

        user_index = user_mapping[customer_id]

        purchased_indices = matrix[user_index].indices

        history_counts.append(len(purchased_indices))
        relevant_counts.append(len(relevant_products))

        collaborative_scores = get_user_based_scores(
            matrix,
            user_index,
            top_k=20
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

        positive_user_candidates.append(
            int(np.count_nonzero(collaborative_scores > 0))
        )

        positive_item_candidates.append(
            int(np.count_nonzero(item_scores > 0))
        )

        model_scores = {
            "Popularity": popularity_scores,
            "User-based CF": collaborative_scores,
            "Item-item CF": item_scores,
            "Hybrid": hybrid_scores
        }

        customer_result = {
            "customer_id": customer_id,
            "training_products": len(purchased_indices),
            "relevant_test_products": len(relevant_products)
        }

        for model_name, scores in model_scores.items():

            recommendations = get_top_recommendations(
                scores,
                purchased_indices,
                reverse_product_mapping,
                top_n=10
            )

            hits = len(
                set(recommendations) & relevant_products
            )

            model_hits[model_name] += hits

            recommendation_counts[model_name].append(
                len(recommendations)
            )

            customer_result[model_name + "_hits"] = hits

            customer_result[
                model_name + "_recommendation_count"
            ] = len(recommendations)

            if customer_id == next(iter(evaluation_users)):
                customer_result[model_name + "_recommendations"] = (
                    recommendations
                )

        example_rows.append(customer_result)

    # 5. Summary statistics
    print("\nCUSTOMER INTERACTION ANALYSIS")
    print("-" * 75)

    print(
        f"Average training products per customer: "
        f"{np.mean(history_counts):.2f}"
    )

    print(
        f"Median training products per customer: "
        f"{np.median(history_counts):.0f}"
    )

    print(
        f"Average relevant test products: "
        f"{np.mean(relevant_counts):.2f}"
    )

    print(
        f"Average relevant products per customer: "
        f"{np.mean(relevant_counts):.2f}"
    )

    print("\nUSER SIMILARITY ANALYSIS")
    print("-" * 75)

    print(
        f"Average positive-score candidate products: "
        f"{np.mean(positive_user_candidates):.2f}"
    )

    print(
        f"Customers with no user-based candidates: "
        f"{sum(x == 0 for x in positive_user_candidates)}"
    )

    print("\nITEM SIMILARITY ANALYSIS")
    print("-" * 75)

    print(
        f"Average positive-score candidate products: "
        f"{np.mean(positive_item_candidates):.2f}"
    )

    print(
        f"Customers with no item-based candidates: "
        f"{sum(x == 0 for x in positive_item_candidates)}"
    )

    print("\nRECOMMENDATION HIT ANALYSIS")
    print("-" * 75)

    for model_name in model_hits:
        counts = recommendation_counts[model_name]

        print(f"\n{model_name}")
        print(f"Total relevant hits: {model_hits[model_name]}")
        print(
            f"Customers with recommendations: "
            f"{sum(count > 0 for count in counts)}"
        )
        print(
            f"Customers receiving 10 recommendations: "
            f"{sum(count >= 10 for count in counts)}"
        )
        print(
            f"Average recommendations per customer: "
            f"{np.mean(counts):.3f}"
        )

    # 6. Save customer-level diagnostics
    report_path = (
        "reports/recommendation_diagnostics.csv"
    )

    pd.DataFrame(example_rows).to_csv(
        report_path,
        index=False
    )

    print("\nDIAGNOSTIC REPORT SAVED")
    print(report_path)

    print("\nDIAGNOSTIC AUDIT COMPLETED")


if __name__ == "__main__":
    main()