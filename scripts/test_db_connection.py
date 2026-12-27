
import sys
from pathlib import Path

# Find the project root directory
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Add project root to Python's import path
sys.path.insert(0, str(PROJECT_ROOT))

from src.database.connection import test_connection


if __name__ == "__main__":
    test_connection()
