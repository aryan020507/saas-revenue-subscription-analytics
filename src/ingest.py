"""Load cleaned SaaS CSV files into PostgreSQL."""

import argparse
from pathlib import Path

import pandas as pd
from sqlalchemy import text

from src.database import engine


DATA_DIR = Path(__file__).resolve().parent.parent / "data" / "processed"
SCHEMA = "analytics"

# Parent tables are loaded before tables with customer foreign keys.
TABLE_CONFIG = {
    "customers": {
        "file": "customers.csv",
        "columns": [
            "customer_id", "company_name", "industry", "employee_size",
            "signup_date", "sales_rep", "acquisition_channel", "country",
            "lifetime_value",
        ],
        "date_columns": ["signup_date"],
    },
    "subscriptions": {
        "file": "subscriptions.csv",
        "columns": [
            "customer_id", "plan_type", "mrr", "start_date", "end_date",
            "churned", "country", "acquisition_channel", "lifetime_value",
            "tenure_months",
        ],
        "date_columns": ["start_date", "end_date"],
    },
    "monthly_revenue": {
        "file": "monthly_revenue.csv",
        "columns": [
            "customer_id", "month", "year", "quarter", "month_number",
            "month_name", "mrr", "event_type",
        ],
        "date_columns": ["month"],
    },
    "marketing_spend": {
        "file": "marketing_spend.csv",
        "columns": [
            "month", "year", "quarter", "month_number", "month_name",
            "channel", "spend",
        ],
        "date_columns": ["month"],
    },
    "subscription_events": {
        "file": "subscription_events.csv",
        "columns": [
            "event_id", "customer_id", "event_date", "event_type",
            "old_mrr", "new_mrr", "delta_mrr",
        ],
        "date_columns": ["event_date"],
    },
}


def read_cleaned_files() -> dict[str, pd.DataFrame]:
    """Read files and validate their expected columns and date values."""

    dataframes = {}

    for table_name, config in TABLE_CONFIG.items():
        file_path = DATA_DIR / config["file"]

        if not file_path.is_file():
            raise FileNotFoundError(f"Required input file not found: {file_path}")

        dataframe = pd.read_csv(file_path, keep_default_na=False)

        expected_columns = config["columns"]

        if dataframe.columns.tolist() != expected_columns:
            raise ValueError(
                f"Unexpected columns in {config['file']}.\n"
                f"Expected: {expected_columns}\n"
                f"Received: {dataframe.columns.tolist()}"
            )

        for column in config["date_columns"]:
            values = dataframe[column].replace("", pd.NA)

            parsed_dates = pd.to_datetime(
                values,
                format="%Y-%m-%d",
                errors="raise",
            )

            # Convert to Python date objects; preserve missing dates as None.
            dataframe[column] = (
                parsed_dates.dt.date.astype(object).where(
                    parsed_dates.notna(), None
                )
            )

        dataframes[table_name] = dataframe

    return dataframes


def get_table_counts(connection) -> dict[str, int]:
    """Return the current row count of each target table."""

    counts = {}

    for table_name in TABLE_CONFIG:
        query = text(
            f'SELECT COUNT(*) FROM "{SCHEMA}"."{table_name}"'
        )
        counts[table_name] = connection.execute(query).scalar_one()

    return counts


def ensure_tables_are_empty(counts: dict[str, int]) -> None:
    """Prevent accidental duplicate loading into populated tables."""

    populated = {
        table: count
        for table, count in counts.items()
        if count != 0
    }

    if populated:
        raise RuntimeError(
            "Loading stopped because target tables are not empty: "
            f"{populated}"
        )


def run_dry_run(dataframes: dict[str, pd.DataFrame]) -> None:
    """Validate inputs and database state without inserting data."""

    with engine.connect() as connection:
        counts = get_table_counts(connection)

    ensure_tables_are_empty(counts)

    print("Dry run passed. No data was inserted.")
    print("\nInput file row counts:")

    for table_name, dataframe in dataframes.items():
        print(f"{table_name}: {len(dataframe):,} rows")

    print("\nAll target PostgreSQL tables are empty.")


def load_data(dataframes: dict[str, pd.DataFrame]) -> None:
    """Insert all five datasets atomically in a single transaction."""

    loaded_counts = {}

    with engine.begin() as connection:
        # Recheck inside the transaction before inserting anything.
        current_counts = get_table_counts(connection)
        ensure_tables_are_empty(current_counts)

        for table_name, dataframe in dataframes.items():
            dataframe.to_sql(
                name=table_name,
                con=connection,
                schema=SCHEMA,
                if_exists="append",
                index=False,
                method="multi",
                chunksize=1000,
            )

            actual_count = connection.execute(
                text(
                    f'SELECT COUNT(*) FROM "{SCHEMA}"."{table_name}"'
                )
            ).scalar_one()

            expected_count = len(dataframe)

            if actual_count != expected_count:
                raise RuntimeError(
                    f"Row-count mismatch for {table_name}: "
                    f"expected {expected_count}, found {actual_count}"
                )

            loaded_counts[table_name] = actual_count

    # Reaching this point means the transaction committed successfully.
    print("All datasets loaded and verified successfully.")

    for table_name, count in loaded_counts.items():
        print(f"{table_name}: {count:,} rows")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Load cleaned SaaS data into PostgreSQL."
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Validate files and database state without inserting data.",
    )
    args = parser.parse_args()

    dataframes = read_cleaned_files()

    if args.dry_run:
        run_dry_run(dataframes)
    else:
        load_data(dataframes)


if __name__ == "__main__":
    main()
