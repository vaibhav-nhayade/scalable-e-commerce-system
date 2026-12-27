
import sys
from pathlib import Path

from sqlalchemy import text

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.database.connection import engine


TABLES = [
    "customers",
    "sellers",
    "products",
    "category_translation",
    "geolocation",
    "orders",
    "order_items",
    "payments",
    "reviews",
]


def validate_table_counts():
    """Display the number of records in each Olist table."""

    print("\nDATABASE ROW-COUNT VALIDATION")
    print("-" * 45)

    with engine.connect() as connection:

        for table in TABLES:

            query = text(
                f'SELECT COUNT(*) FROM olist."{table}"'
            )

            count = connection.execute(query).scalar_one()

            print(f"{table:25} {count:>12,}")


def validate_order_customer_relationship():
    """Check orders that reference missing customers."""

    query = text("""
        SELECT COUNT(*)
        FROM olist.orders o
        LEFT JOIN olist.customers c
            ON o.customer_id = c.customer_id
        WHERE c.customer_id IS NULL;
    """)

    with engine.connect() as connection:

        invalid_count = connection.execute(query).scalar_one()

    print("\nORDER-CUSTOMER VALIDATION")

    if invalid_count == 0:
        print("PASS: All orders reference existing customers.")
    else:
        print(
            f"FAIL: {invalid_count} orders have missing customers."
        )


def main():

    try:
        validate_table_counts()
        validate_order_customer_relationship()

        print("\nDatabase validation completed.")

    except Exception as error:
        print("\nDatabase validation failed.")
        print(error)
        raise

    finally:
        engine.dispose()


if __name__ == "__main__":
    main()
