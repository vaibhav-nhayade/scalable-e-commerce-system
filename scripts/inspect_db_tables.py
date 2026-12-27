
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from sqlalchemy import text
from src.database.connection import engine


query = text("""
    SELECT
        table_name,
        column_name,
        data_type,
        is_nullable
    FROM information_schema.columns
    WHERE table_schema = 'olist'
    ORDER BY table_name, ordinal_position;
""")

with engine.connect() as connection:
    results = connection.execute(query)

    for row in results:
        print(row)
