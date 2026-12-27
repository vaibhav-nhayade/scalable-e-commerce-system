
from pathlib import Path
import pandas as pd

# Locate the project root
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Dataset directory
DATA_DIR = PROJECT_ROOT / "data" / "raw"

# Expected CSV files
csv_files = list(DATA_DIR.glob("*.csv"))

print("=" * 50)
print("SCALABLE E-COMMERCE SYSTEM")
print("DATASET VERIFICATION")
print("=" * 50)

print(f"\nTotal CSV files found: {len(csv_files)}")

for file in sorted(csv_files):
    df = pd.read_csv(file)

    print(f"\nDataset: {file.name}")
    print(f"Rows: {df.shape[0]}")
    print(f"Columns: {df.shape[1]}")
    print(f"Size: {file.stat().st_size / 1024:.2f} KB")

print("\nDataset verification completed.")
