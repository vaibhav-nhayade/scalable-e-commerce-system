
from src.recommendation.hybrid_recommender import (
    get_hybrid_recommendations
)


def main():

    print("\nHYBRID RECOMMENDATION ENGINE")
    print("=" * 65)

    customer_id = input(
        "\nEnter customer_unique_id: "
    ).strip()

    if not customer_id:
        print("Customer ID is required.")
        return

    try:
        recommendations = get_hybrid_recommendations(
            customer_unique_id=customer_id,
            top_n=10,
            top_k=20
        )

        print("\nFINAL HYBRID RECOMMENDATIONS")
        print("-" * 65)

        if recommendations.empty:
            print("No recommendations available.")
        else:
            print(
                recommendations.to_string(index=False)
            )

        print("\nHybrid recommendation execution completed.")

    except ValueError as error:
        print(f"\nInput error: {error}")

    except Exception as error:
        print(f"\nExecution failed: {error}")
        raise


if __name__ == "__main__":
    main()
