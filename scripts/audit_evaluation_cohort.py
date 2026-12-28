
import pandas as pd

from src.evaluation.evaluate_recommenders import (
    load_purchase_data,
    temporal_train_test_split
)


def main():

    print("\nEVALUATION COHORT AUDIT")
    print("=" * 70)

    data = load_purchase_data()

    train, test, cutoff = temporal_train_test_split(data)

    print(f"\nCutoff: {cutoff}")

    # Customers present in training and testing.
    train_customers = set(train["customer_unique_id"])
    test_customers = set(test["customer_unique_id"])

    customers_in_both = train_customers & test_customers

    # Products available in the training catalog.
    train_products = set(train["product_id"])

    # Products purchased by each customer.
    train_customer_products = (
        train.groupby("customer_unique_id")["product_id"]
        .apply(set)
        .to_dict()
    )

    test_customer_products = (
        test.groupby("customer_unique_id")["product_id"]
        .apply(set)
        .to_dict()
    )

    customers_with_unseen_test_products = 0
    customers_with_catalog_relevant_products = 0

    total_test_products = 0
    test_products_in_catalog = 0

    for customer_id in customers_in_both:

        previous = train_customer_products.get(
            customer_id, set()
        )

        actual = test_customer_products.get(
            customer_id, set()
        )

        unseen = actual - previous

        if unseen:
            customers_with_unseen_test_products += 1

        relevant = unseen & train_products

        if relevant:
            customers_with_catalog_relevant_products += 1

        total_test_products += len(unseen)
        test_products_in_catalog += len(relevant)

    print("\nCUSTOMER COHORT")
    print("-" * 70)

    print(f"Total customers: {data['customer_unique_id'].nunique():,}")
    print(f"Customers in training: {len(train_customers):,}")
    print(f"Customers in testing: {len(test_customers):,}")
    print(f"Customers in both: {len(customers_in_both):,}")

    print("\nTEST PRODUCT ANALYSIS")
    print("-" * 70)

    print(
        "Customers with unseen test products:",
        customers_with_unseen_test_products
    )

    print(
        "Customers with relevant products in training catalog:",
        customers_with_catalog_relevant_products
    )

    print(f"Total unseen test products: {total_test_products:,}")
    print(f"Unseen products in training catalog: {test_products_in_catalog:,}")

    print("\nCOHORT AUDIT COMPLETED")


if __name__ == "__main__":
    main()
