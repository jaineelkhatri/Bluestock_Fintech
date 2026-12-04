
import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"

def inspect_datasets():
    csv_files = sorted(RAW_DIR.glob("*.csv"))

    if not csv_files:
        print("No CSV files found.")
        return

    print("Total CSV files:", len(csv_files))

    for file in csv_files:
        try:
            df = pd.read_csv(file)

            print("\n" + "=" * 60)
            print("Dataset:", file.name)
            print("Shape:", df.shape)
            print("\nData Types:")
            print(df.dtypes)
            print("\nFirst 5 rows:")
            print(df.head())
            print("\nMissing values:")
            print(df.isnull().sum())
            print("\nDuplicate rows:", df.duplicated().sum())

        except Exception as error:
            print(f"Error loading {file.name}: {error}")

if __name__ == "__main__":
    inspect_datasets()
