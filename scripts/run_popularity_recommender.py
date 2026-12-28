
from src.recommendation.popularity import (
    get_top_products,
    get_personalized_recommendations
)


def main():

    print("\nPOPULARITY-BASED PRODUCT RECOMMENDER")
    print("=" * 55)

    # Global top 10 products
    print("\nTOP 10 POPULAR PRODUCTS")
    print("-" * 55)

    top_products = get_top_products(top_n=10)

    if top_products.empty:
        print("No products found.")
    else:
        print(top_products.to_string(index=False))

    # Customer-specific recommendations
    print("\nPERSONALIZED RECOMMENDATIONS")
    print("-" * 55)

    customer_id = input(
        "Enter customer_unique_id (or press Enter to skip): "
    ).strip()

    if customer_id:

        try:
            recommendations = get_personalized_recommendations(
                customer_unique_id=customer_id,
                top_n=10
            )

            if recommendations.empty:
                print("No recommendations available.")
            else:
                print(recommendations.to_string(index=False))

        except ValueError as error:
            print(f"Error: {error}")

    print("\nRecommendation execution completed.")


if __name__ == "__main__":
    main()
