
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from sqlalchemy import inspect, text
from src.database.connection import engine


EXPECTED_TABLES = {
    "categories",
    "brands",
    "products",
    "product_sources",
    "product_descriptions",
    "category_sources",
}


def main():
    inspector = inspect(engine)

    print("\n========== COMMERCE SCHEMA VERIFICATION ==========\n")

    # 1. Schema existence
    schema_exists = inspector.has_schema("commerce")
    print(f"Commerce schema exists: {schema_exists}")

    if not schema_exists:
        raise RuntimeError("Commerce schema was not found.")

    # 2. Table verification
    actual_tables = set(inspector.get_table_names(schema="commerce"))

    print("\nTables found:")
    for table in sorted(actual_tables):
        print(f"  - {table}")

    missing_tables = EXPECTED_TABLES - actual_tables
    unexpected_tables = actual_tables - EXPECTED_TABLES

    print(f"\nExpected tables: {len(EXPECTED_TABLES)}")
    print(f"Actual tables: {len(actual_tables)}")

    if missing_tables:
        print(f"Missing tables: {sorted(missing_tables)}")

    if unexpected_tables:
        print(f"Unexpected tables: {sorted(unexpected_tables)}")

    # 3. Column and index verification
    print("\n========== TABLE DETAILS ==========")

    for table in sorted(EXPECTED_TABLES & actual_tables):
        columns = inspector.get_columns(table, schema="commerce")
        indexes = inspector.get_indexes(table, schema="commerce")
        foreign_keys = inspector.get_foreign_keys(table, schema="commerce")
        primary_key = inspector.get_pk_constraint(table, schema="commerce")

        print(f"\nTable: commerce.{table}")
        print(f"Columns: {len(columns)}")
        print(f"Indexes: {len(indexes)}")
        print(f"Foreign keys: {len(foreign_keys)}")
        print(f"Primary key: {primary_key.get('constrained_columns')}")

    # 4. Trigger verification
    with engine.connect() as connection:
        triggers = connection.execute(text("""
    SELECT DISTINCT
        event_object_table,
        trigger_name
    FROM information_schema.triggers
    WHERE trigger_schema = 'commerce'
    ORDER BY event_object_table, trigger_name
""")).fetchall()

        functions = connection.execute(text("""
            SELECT
                p.proname
            FROM pg_proc p
            JOIN pg_namespace n
                ON n.oid = p.pronamespace
            WHERE n.nspname = 'commerce'
              AND p.proname IN (
                  'set_updated_at',
                  'prevent_category_cycle'
              )
            ORDER BY p.proname
        """)).fetchall()

    print("\n========== TRIGGERS ==========")
    for trigger in triggers:
        print(f"  {trigger[0]}: {trigger[1]}")

    print(f"\nTotal triggers: {len(triggers)}")

    print("\n========== FUNCTIONS ==========")
    for function in functions:
        print(f"  {function[0]}")

    print(f"\nTotal expected functions found: {len(functions)}")

    # 5. Final structural result
    success = (
        actual_tables == EXPECTED_TABLES
        and len(triggers) == 7
        and {row[0] for row in functions}
        == {"set_updated_at", "prevent_category_cycle"}
    )

    print("\n========== FINAL RESULT ==========")
    print("PASS: Commerce schema structure verified."
          if success else
          "FAIL: Some expected database objects are missing.")

    if not success:
        raise RuntimeError("Commerce schema verification failed.")


if __name__ == "__main__":
    try:
        main()
    finally:
        engine.dispose()
