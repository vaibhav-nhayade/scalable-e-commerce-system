import os

from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

# Load environment variables from the project root
PROJECT_ROOT = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "../../")
)

load_dotenv(os.path.join(PROJECT_ROOT, ".env"))

# Read database configuration
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = int(os.getenv("DB_PORT", "5432"))
DB_NAME = os.getenv("DB_NAME")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")

# Validate configuration
required_values = {
    "DB_NAME": DB_NAME,
    "DB_USER": DB_USER,
    "DB_PASSWORD": DB_PASSWORD,
}

missing_values = [
    key for key, value in required_values.items()
    if not value
]

if missing_values:
    raise ValueError(
        f"Missing database configuration: {missing_values}"
    )

# Construct database URL safely
DATABASE_URL = URL.create(
    drivername="postgresql+pg8000",
    username=DB_USER,
    password=DB_PASSWORD,
    host=DB_HOST,
    port=DB_PORT,
    database=DB_NAME,
)

# Create SQLAlchemy engine
engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    echo=False,
)


def test_connection():
    """
    Test the PostgreSQL database connection.
    """
    try:
        with engine.connect() as connection:
            result = connection.execute(
                text("SELECT version();")
            )

            version = result.scalar()

            print("PostgreSQL connection successful.")
            print(f"Database: {DB_NAME}")
            print(f"Server: {version}")

            return True

    except Exception as error:
        print("PostgreSQL connection failed.")
        print(f"Error: {error}")

        return False