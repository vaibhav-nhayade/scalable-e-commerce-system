
from src.recommendation.collaborative_filtering import (
    get_collaborative_recommendations
)


def main():

    print("\nADVANCED COLLABORATIVE FILTERING")
    print("=" * 60)

    customer_id = input(
        "\nEnter customer_unique_id: "
    ).strip()

    if not customer_id:
        print("Customer ID is required.")
        return

    try:
        print("\nGenerating recommendations...")
        print("Please wait while similar customers are identified.")

        recommendations = get_collaborative_recommendations(
            customer_unique_id=customer_id,
            top_n=10,
            top_k=20
        )

        print("\nCOLLABORATIVE FILTERING RESULTS")
        print("-" * 60)

        if recommendations.empty:
            print("No recommendations available for this customer.")
        else:
            print(
                recommendations.to_string(index=False)
            )

        print("\nRecommendation execution completed.")

    except ValueError as error:
        print(f"\nError: {error}")

    except Exception as error:
        print(f"\nUnexpected execution error: {error}")


if __name__ == "__main__":
    main()
