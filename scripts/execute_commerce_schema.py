
import sys
from pathlib import Path

# Add project root to Python import path.
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from sqlalchemy import text
from src.database.connection import engine


def main():
    sql_file = PROJECT_ROOT / "scripts" / "create_commerce_schema.sql"

    if not sql_file.exists():
        raise FileNotFoundError(f"SQL file not found: {sql_file}")

    sql = sql_file.read_text(encoding="utf-8")

    print(f"SQL file: {sql_file}")
    print(f"SQL size: {len(sql)} characters")

    try:
        # Execute the complete PostgreSQL script using the
        # existing database connection.
        with engine.connect() as connection:
            connection.exec_driver_sql(sql)

        print("\nCommerce schema creation completed successfully.")

    except Exception as exc:
        print("\nCommerce schema creation failed.")
        print(f"Error: {exc}")
        raise

    finally:
        engine.dispose()


if __name__ == "__main__":
    main()
