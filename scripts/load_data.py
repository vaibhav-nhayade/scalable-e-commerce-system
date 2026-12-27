
import sys
from pathlib import Path

import pandas as pd
from sqlalchemy import text

# ============================================================
# PROJECT CONFIGURATION
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.database.connection import engine

PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"

# Load parent tables before dependent tables.
LOAD_ORDER = [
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

# CSV column names -> PostgreSQL column names.
COLUMN_MAPPING = {
    "customers": {
        "customer_id": "customer_id",
        "customer_unique_id": "customer_unique_id",
        "customer_zip_code_prefix": "customer_zip_code_prefix",
        "customer_city": "customer_city",
        "customer_state": "customer_state",
    },

    "sellers": {
        "seller_id": "seller_id",
        "seller_zip_code_prefix": "seller_zip_code_prefix",
        "seller_city": "seller_city",
        "seller_state": "seller_state",
    },

    "products": {
        "product_id": "product_id",
        "product_category_name": "product_category_name",
        "product_name_lenght": "product_name_length",
        "product_description_lenght": "product_description_length",
        "product_photos_qty": "product_photos_qty",
        "product_weight_g": "product_weight_g",
        "product_length_cm": "product_length_cm",
        "product_height_cm": "product_height_cm",
        "product_width_cm": "product_width_cm",
    },

    "category_translation": {
        "product_category_name": "product_category_name",
        "product_category_name_english": "product_category_name_english",
    },

    "geolocation": {
        "geolocation_zip_code_prefix": "geolocation_zip_code_prefix",
        "geolocation_lat": "geolocation_lat",
        "geolocation_lng": "geolocation_lng",
        "geolocation_city": "geolocation_city",
        "geolocation_state": "geolocation_state",
    },

    "orders": {
        "order_id": "order_id",
        "customer_id": "customer_id",
        "order_status": "order_status",
        "order_purchase_timestamp": "order_purchase_timestamp",
        "order_approved_at": "order_approved_at",
        "order_delivered_carrier_date": "order_delivered_carrier_date",
        "order_delivered_customer_date": "order_delivered_customer_date",
        "order_estimated_delivery_date": "order_estimated_delivery_date",
    },

    "order_items": {
        "order_id": "order_id",
        "order_item_id": "order_item_id",
        "product_id": "product_id",
        "seller_id": "seller_id",
        "shipping_limit_date": "shipping_limit_date",
        "price": "price",
        "freight_value": "freight_value",
    },

    "payments": {
        "order_id": "order_id",
        "payment_sequential": "payment_sequential",
        "payment_type": "payment_type",
        "payment_installments": "payment_installments",
        "payment_value": "payment_value",
    },

    "reviews": {
        "review_id": "review_id",
        "order_id": "order_id",
        "review_score": "review_score",
        "review_comment_title": "review_comment_title",
        "review_comment_message": "review_comment_message",
        "review_creation_date": "review_creation_date",
        "review_answer_timestamp": "review_answer_timestamp",
    },
}

# Integer columns that may be read as floats by Pandas.
INTEGER_COLUMNS = {
    "products": [
        "product_name_lenght",
        "product_description_lenght",
        "product_photos_qty",
    ],
    "order_items": [
        "order_item_id",
    ],
    "payments": [
        "payment_sequential",
        "payment_installments",
    ],
    "reviews": [
        "review_score",
    ],
}


# ============================================================
# DATA VALIDATION
# ============================================================

def count_csv_rows(file_path: Path, chunk_size: int = 50000) -> int:
    """Count CSV data rows without loading the entire file."""

    total = 0

    for chunk in pd.read_csv(
        file_path,
        chunksize=chunk_size,
    ):
        total += len(chunk)

    return total


def convert_integer_columns(
    chunk: pd.DataFrame,
    table_name: str,
) -> pd.DataFrame:
    """Convert specified columns to nullable integer values."""

    for column in INTEGER_COLUMNS.get(table_name, []):

        if column not in chunk.columns:
            continue

        values = pd.to_numeric(
            chunk[column],
            errors="coerce",
        )

        invalid_values = (
            values.notna() & (values % 1 != 0)
        )

        if invalid_values.any():
            raise ValueError(
                f"Non-integral values found in "
                f"{table_name}.{column}"
            )

        chunk[column] = values.astype("Int64")

    return chunk


# ============================================================
# DATABASE HELPERS
# ============================================================

def get_database_row_count(table_name: str) -> int:
    """Return the current row count of an Olist table."""

    query = text(
        f'SELECT COUNT(*) FROM olist."{table_name}"'
    )

    with engine.connect() as connection:
        return connection.execute(query).scalar_one()


def load_table(
    table_name: str,
    chunk_size: int = 10000,
) -> int:
    """Load one processed CSV into PostgreSQL."""

    file_path = PROCESSED_DIR / f"{table_name}.csv"

    if not file_path.exists():
        raise FileNotFoundError(
            f"Dataset not found: {file_path}"
        )

    column_mapping = COLUMN_MAPPING[table_name]
    expected_columns = list(column_mapping.keys())

    print(f"\nChecking {table_name}...")

    expected_rows = count_csv_rows(file_path)
    existing_rows = get_database_row_count(table_name)

    # Skip only when the table is already completely loaded.
    if existing_rows == expected_rows:
        print(
            f"Already loaded: {existing_rows:,} rows. Skipping."
        )
        return existing_rows

    # Never blindly append to a partially loaded table.
    if existing_rows > 0:
        raise RuntimeError(
            f"Partial data detected in {table_name}. "
            f"Database has {existing_rows:,} rows, "
            f"but CSV contains {expected_rows:,} rows. "
            "Stop and reconcile this table before loading."
        )

    total_loaded = 0

    print(f"Loading {table_name}...")
    print(f"Expected rows: {expected_rows:,}")

    for chunk_number, chunk in enumerate(
        pd.read_csv(
            file_path,
            chunksize=chunk_size,
            keep_default_na=True,
        ),
        start=1,
    ):

        # Validate CSV structure.
        missing_columns = (
            set(expected_columns) - set(chunk.columns)
        )

        if missing_columns:
            raise ValueError(
                f"{table_name} is missing columns: "
                f"{sorted(missing_columns)}"
            )

        chunk = chunk[expected_columns].copy()

        # Correct integer columns before renaming.
        chunk = convert_integer_columns(
            chunk,
            table_name,
        )

        # Match database column names.
        chunk = chunk.rename(
            columns=column_mapping
        )

        # Convert Pandas missing values to Python None.
        chunk = chunk.astype(object).where(
            pd.notna(chunk),
            None,
        )

        records = chunk.to_dict(
            orient="records"
        )

        if not records:
            continue

        column_names = list(
            column_mapping.values()
        )

        insert_columns = ", ".join(
            f'"{column}"'
            for column in column_names
        )

        parameter_names = ", ".join(
            f":{column}"
            for column in column_names
        )

        statement = text(
            f"""
            INSERT INTO olist."{table_name}"
            ({insert_columns})
            VALUES ({parameter_names})
            """
        )

        # Each chunk is committed as one transaction.
        with engine.begin() as connection:
            connection.execute(
                statement,
                records,
            )

        total_loaded += len(records)

        print(
            f"  Chunk {chunk_number}: "
            f"{len(records):,} rows loaded"
        )

    if total_loaded != expected_rows:
        raise RuntimeError(
            f"Row-count mismatch for {table_name}: "
            f"loaded {total_loaded:,}, "
            f"expected {expected_rows:,}"
        )

    print(
        f"Completed {table_name}: "
        f"{total_loaded:,} rows"
    )

    return total_loaded


# ============================================================
# MAIN EXECUTION
# ============================================================

def main():

    results = {}

    try:
        # Verify database connection.
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        print("Database connection verified.")

        for table_name in LOAD_ORDER:

            results[table_name] = load_table(
                table_name,
                chunk_size=10000,
            )

        print("\n========== LOADING SUMMARY ==========")

        for table_name, count in results.items():
            print(
                f"{table_name:25} {count:>12,}"
            )

        print("\nAll datasets loaded successfully.")

    except Exception as error:

        print("\nDATA LOADING FAILED.")
        print(f"Error: {error}")

        raise

    finally:
        engine.dispose()


if __name__ == "__main__":
    main()
