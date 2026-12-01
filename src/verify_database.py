"""Compare every loaded PostgreSQL value with its cleaned CSV source."""

from decimal import Decimal, InvalidOperation
from pathlib import Path

import pandas as pd
from sqlalchemy import text

from src.database import engine
from src.ingest import DATA_DIR, SCHEMA, TABLE_CONFIG


PRIMARY_KEYS = {
    "customers": ["customer_id"],
    "subscriptions": ["customer_id"],
    "monthly_revenue": ["customer_id", "month"],
    "marketing_spend": ["month", "channel"],
    "subscription_events": ["event_id"],
}

DATE_COLUMNS = {
    "customers": ["signup_date"],
    "subscriptions": ["start_date", "end_date"],
    "monthly_revenue": ["month"],
    "marketing_spend": ["month"],
    "subscription_events": ["event_date"],
}

MONEY_COLUMNS = {
    "customers": ["lifetime_value"],
    "subscriptions": ["mrr", "lifetime_value"],
    "monthly_revenue": ["mrr"],
    "marketing_spend": ["spend"],
    "subscription_events": ["old_mrr", "new_mrr", "delta_mrr"],
}


def normalize_value(value, column, table_name):
    """Convert source and database values to comparable representations."""

    if column in DATE_COLUMNS[table_name]:
        if pd.isna(value) or value == "":
            return None
        return pd.Timestamp(value).strftime("%Y-%m-%d")

    if column in MONEY_COLUMNS[table_name]:
        if pd.isna(value):
            return None
        try:
            return Decimal(str(value)).quantize(Decimal("0.01"))
        except InvalidOperation as exc:
            raise ValueError(
                f"Invalid monetary value in {table_name}.{column}: {value}"
            ) from exc

    if pd.isna(value):
        return None

    if column in {"event_id", "year", "month_number", "churned", "tenure_months"}:
        return int(value)

    return str(value)


def normalize_dataframe(dataframe, table_name):
    """Normalize values so CSV and PostgreSQL types can be compared."""

    normalized = dataframe.copy()

    for column in normalized.columns:
        normalized[column] = normalized[column].map(
            lambda value: normalize_value(value, column, table_name)
        )

    return normalized


def main():
    print("Starting source-to-database comparison...\n")

    with engine.connect() as connection:
        for table_name, config in TABLE_CONFIG.items():
            source_path = DATA_DIR / config["file"]

            source = pd.read_csv(
                source_path,
                keep_default_na=False,
            )

            database = pd.read_sql_query(
                text(f'SELECT * FROM "{SCHEMA}"."{table_name}"'),
                connection,
            )

            if source.columns.tolist() != database.columns.tolist():
                raise AssertionError(
                    f"Column mismatch in {table_name}."
                )

            keys = PRIMARY_KEYS[table_name]

            source = source.sort_values(
                by=keys,
                kind="stable",
            ).reset_index(drop=True)

            database = database.sort_values(
                by=keys,
                kind="stable",
            ).reset_index(drop=True)

            source = normalize_dataframe(source, table_name)
            database = normalize_dataframe(database, table_name)

            try:
                pd.testing.assert_frame_equal(
                    source,
                    database,
                    check_dtype=False,
                    check_exact=True,
                )
            except AssertionError as exc:
                raise AssertionError(
                    f"Source-to-database comparison failed for {table_name}."
                ) from exc

            print(
                f"PASS: {table_name} "
                f"({len(source):,} rows, all columns match)"
            )

    print("\nAll five tables match their cleaned CSV sources exactly.")


if __name__ == "__main__":
    main()
