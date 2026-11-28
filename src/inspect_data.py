from pathlib import Path

import pandas as pd


RAW_DATA_DIR = Path("data/raw")

CSV_FILES = [
    "customers.csv",
    "subscriptions.csv",
    "monthly_revenue.csv",
    "marketing_spend.csv",
    "subscription_events.csv",
]


def inspect_csv(file_path: Path) -> None:
    print("\n" + "=" * 80)
    print(f"FILE: {file_path.name}")
    print("=" * 80)

    df = pd.read_csv(file_path)

    print(f"\nRows: {df.shape[0]:,}")
    print(f"Columns: {df.shape[1]:,}")
    print(f"Memory usage: {df.memory_usage(deep=True).sum() / 1024**2:.2f} MB")

    print("\n--- COLUMN NAMES ---")
    for column in df.columns:
        print(f"- {column}")

    print("\n--- DATA TYPES ---")
    print(df.dtypes.to_string())

    print("\n--- MISSING VALUES ---")
    missing = df.isnull().sum()
    missing = missing[missing > 0]

    if missing.empty:
        print("No missing values detected.")
    else:
        print(missing.to_string())

    print("\n--- DUPLICATE ROWS ---")
    print(f"Exact duplicate rows: {df.duplicated().sum():,}")

    print("\n--- FIRST THREE RECORDS ---")
    print(df.head(3).to_string(index=False))

    print("\n--- BASIC NUMERICAL SUMMARY ---")
    print(df.describe(include="number").to_string())


def main() -> None:
    if not RAW_DATA_DIR.exists():
        raise FileNotFoundError(f"Directory not found: {RAW_DATA_DIR}")

    for filename in CSV_FILES:
        file_path = RAW_DATA_DIR / filename

        if not file_path.exists():
            print(f"\nWARNING: Missing file: {file_path}")
            continue

        inspect_csv(file_path)


if __name__ == "__main__":
    main()
