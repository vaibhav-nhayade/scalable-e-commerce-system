
from src.recommendation.interaction_matrix import (
    get_user_item_interactions,
    build_user_item_matrix
)


def main():

    print("\nUSER-ITEM INTERACTION MATRIX")
    print("=" * 55)

    # Step 1: Retrieve purchase interactions
    print("\n[1/3] Retrieving customer purchase interactions...")

    interactions = get_user_item_interactions()

    if interactions.empty:
        print("No purchase interactions found.")
        return

    print(
        f"Total customer-product interactions: "
        f"{len(interactions):,}"
    )

    # Step 2: Build sparse matrix
    print("\n[2/3] Building sparse interaction matrix...")

    matrix, user_mapping, product_mapping = (
        build_user_item_matrix(interactions)
    )

    # Step 3: Calculate matrix statistics
    print("\n[3/3] Calculating matrix statistics...")

    total_customers, total_products = matrix.shape
    total_cells = total_customers * total_products

    density = (
        (matrix.nnz / total_cells) * 100
        if total_cells > 0
        else 0
    )

    print("\nMATRIX SUMMARY")
    print("-" * 55)

    print(f"Unique customers       : {total_customers:,}")
    print(f"Unique products        : {total_products:,}")
    print(f"Matrix dimensions      : {matrix.shape}")
    print(f"Non-zero interactions  : {matrix.nnz:,}")
    print(f"Total matrix cells     : {total_cells:,}")
    print(f"Matrix density         : {density:.6f}%")
    print(f"Matrix format          : {matrix.format.upper()}")

    print("\nSAMPLE INTERACTIONS")
    print("-" * 55)

    print(interactions.head(10).to_string(index=False))

    print("\nUSER-ITEM MATRIX CREATED SUCCESSFULLY.")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, RuntimeError) as error:
        print(f"\nExecution failed: {error}")
