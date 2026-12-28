
from src.recommendation.item_similarity import (
    get_similar_products,
    get_item_based_recommendations
)


def main():

    print("\nITEM-ITEM SIMILARITY RECOMMENDER")
    print("=" * 60)

    print("\n1. SIMILAR PRODUCT SEARCH")
    print("-" * 60)

    product_id = input(
        "Enter product_id: "
    ).strip()

    if product_id:

        try:
            similar_products = get_similar_products(
                product_id=product_id,
                top_n=10
            )

            if similar_products.empty:
                print("No similar products found.")
            else:
                print(
                    similar_products.to_string(index=False)
                )

        except ValueError as error:
            print(f"Error: {error}")

    print("\n2. CUSTOMER ITEM-BASED RECOMMENDATIONS")
    print("-" * 60)

    customer_id = input(
        "Enter customer_unique_id: "
    ).strip()

    if customer_id:

        try:
            recommendations = get_item_based_recommendations(
                customer_unique_id=customer_id,
                top_n=10
            )

            if recommendations.empty:
                print("No recommendations available.")
            else:
                print(
                    recommendations.to_string(index=False)
                )

        except ValueError as error:
            print(f"Error: {error}")

    print("\nItem similarity execution completed.")


if __name__ == "__main__":
    main()
