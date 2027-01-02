
import sys
from pathlib import Path
from datetime import datetime, timezone
from uuid import uuid4

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from src.database.connection import engine


def main():
    print("\n========== COMMERCE CONSTRAINT TESTS ==========\n")

    results = {}

    with engine.connect() as connection:
        transaction = connection.begin()

        try:
            # ------------------------------------------------
            # 1. Create temporary category hierarchy
            # ------------------------------------------------
            parent_id = uuid4()
            child_id = uuid4()

            connection.execute(
                text("""
                    INSERT INTO commerce.categories
                        (category_id, category_name, category_slug)
                    VALUES
                        (:id, 'Test Parent', :slug)
                """),
                {"id": parent_id, "slug": f"test-parent-{parent_id}"}
            )

            connection.execute(
                text("""
                    INSERT INTO commerce.categories
                        (category_id, parent_category_id,
                         category_name, category_slug)
                    VALUES
                        (:id, :parent_id, 'Test Child', :slug)
                """),
                {
                    "id": child_id,
                    "parent_id": parent_id,
                    "slug": f"test-child-{child_id}"
                }
            )

            print("Temporary category hierarchy created.")

            # ------------------------------------------------
            # 2. Test updated_at trigger
            # ------------------------------------------------
            old_timestamp = datetime(2000, 1, 1, tzinfo=timezone.utc)

            connection.execute(
                text("""
                    UPDATE commerce.categories
                    SET updated_at = :old_timestamp
                    WHERE category_id = :id
                """),
                {"old_timestamp": old_timestamp, "id": parent_id}
            )

            updated_at = connection.execute(
                text("""
                    SELECT updated_at
                    FROM commerce.categories
                    WHERE category_id = :id
                """),
                {"id": parent_id}
            ).scalar_one()

            results["updated_at trigger"] = updated_at > old_timestamp

            # ------------------------------------------------
            # 3. Test category cycle prevention
            # ------------------------------------------------
            try:
                with connection.begin_nested():
                    connection.execute(
                        text("""
                            UPDATE commerce.categories
                            SET parent_category_id = :child_id
                            WHERE category_id = :parent_id
                        """),
                        {
                            "child_id": child_id,
                            "parent_id": parent_id
                        }
                    )

                results["category cycle prevention"] = False

            except SQLAlchemyError as exc:
                results["category cycle prevention"] = (
                    "cycle" in str(exc).lower()
                )

            # ------------------------------------------------
            # 4. Test negative product weight constraint
            # ------------------------------------------------
            try:
                with connection.begin_nested():
                    connection.execute(
                        text("""
                            INSERT INTO commerce.products
                                (weight_g)
                            VALUES (-10)
                        """)
                    )

                results["negative weight rejected"] = False

            except SQLAlchemyError:
                results["negative weight rejected"] = True

            # ------------------------------------------------
            # 5. Test foreign-key enforcement
            # ------------------------------------------------
            try:
                with connection.begin_nested():
                    connection.execute(
                        text("""
                            INSERT INTO commerce.products
                                (category_id)
                            VALUES (:category_id)
                        """),
                        {"category_id": uuid4()}
                    )

                results["invalid category foreign key rejected"] = False

            except SQLAlchemyError:
                results["invalid category foreign key rejected"] = True

            # ------------------------------------------------
            # 6. Test source mapping uniqueness
            # ------------------------------------------------
            product_id = uuid4()

            connection.execute(
                text("""
                    INSERT INTO commerce.products (product_id)
                    VALUES (:product_id)
                """),
                {"product_id": product_id}
            )

            source_id = f"test-{uuid4()}"

            source_insert = text("""
                INSERT INTO commerce.product_sources
                    (product_id, source_name, external_product_id)
                VALUES
                    (:product_id, 'test_source', :external_id)
            """)

            connection.execute(
                source_insert,
                {"product_id": product_id, "external_id": source_id}
            )

            try:
                with connection.begin_nested():
                    connection.execute(
                        source_insert,
                        {"product_id": product_id, "external_id": source_id}
                    )

                results["duplicate source mapping rejected"] = False

            except SQLAlchemyError:
                results["duplicate source mapping rejected"] = True

        finally:
            transaction.rollback()

    print("\n========== TEST RESULTS ==========\n")

    for test_name, passed in results.items():
        print(f"{'PASS' if passed else 'FAIL'}: {test_name}")

    print(f"\nPassed: {sum(results.values())}/{len(results)}")

    if not all(results.values()):
        raise RuntimeError("One or more commerce constraint tests failed.")

    print("\nAll commerce constraint tests passed.")
    print("Temporary test records were rolled back.")


if __name__ == "__main__":
    try:
        main()
    finally:
        engine.dispose()
