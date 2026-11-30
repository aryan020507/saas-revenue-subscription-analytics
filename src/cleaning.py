
from pathlib import Path

import pandas as pd


RAW_DIR = Path("data/raw")
PROCESSED_DIR = Path("data/processed")


# Expected source columns and their order.
EXPECTED_COLUMNS = {
    "customers": [
        "customer_id",
        "company_name",
        "industry",
        "employee_size",
        "signup_date",
        "sales_rep",
        "acquisition_channel",
        "country",
        "lifetime_value",
    ],
    "subscriptions": [
        "customer_id",
        "plan_type",
        "mrr",
        "start_date",
        "end_date",
        "churned",
        "country",
        "acquisition_channel",
        "lifetime_value",
        "tenure_months",
    ],
    "monthly_revenue": [
        "customer_id",
        "month",
        "year",
        "quarter",
        "month_number",
        "month_name",
        "mrr",
        "event_type",
    ],
    "marketing_spend": [
        "month",
        "year",
        "quarter",
        "month_number",
        "month_name",
        "channel",
        "spend",
    ],
    "subscription_events": [
        "event_id",
        "customer_id",
        "event_date",
        "event_type",
        "old_mrr",
        "new_mrr",
        "delta_mrr",
    ],
}


STRING_COLUMNS = {
    "customers": [
        "customer_id", "company_name", "industry",
        "employee_size", "sales_rep",
        "acquisition_channel", "country",
    ],
    "subscriptions": [
        "customer_id", "plan_type", "country",
        "acquisition_channel",
    ],
    "monthly_revenue": [
        "customer_id", "quarter", "month_name",
        "event_type",
    ],
    "marketing_spend": [
        "quarter", "month_name", "channel",
    ],
    "subscription_events": [
        "customer_id", "event_type",
    ],
}


DATE_COLUMNS = {
    "customers": ["signup_date"],
    "subscriptions": ["start_date", "end_date"],
    "monthly_revenue": ["month"],
    "marketing_spend": ["month"],
    "subscription_events": ["event_date"],
}


INTEGER_COLUMNS = {
    "subscriptions": ["churned", "tenure_months"],
    "monthly_revenue": ["year", "month_number"],
    "marketing_spend": ["year", "month_number"],
    "subscription_events": ["event_id"],
}


FLOAT_COLUMNS = {
    "customers": ["lifetime_value"],
    "subscriptions": ["mrr", "lifetime_value"],
    "monthly_revenue": ["mrr"],
    "marketing_spend": ["spend"],
    "subscription_events": [
        "old_mrr", "new_mrr", "delta_mrr",
    ],
}


ALLOWED_CATEGORIES = {
    ("customers", "industry"): {
        "EdTech", "Finance", "Healthcare",
        "Manufacturing", "Retail", "SaaS",
    },
    ("customers", "employee_size"): {
        "1-10", "11-50", "51-200",
        "201-1000", "1000+",
    },
    ("customers", "acquisition_channel"): {
        "LinkedIn Ads", "Organic", "Paid Search",
        "Partner", "Referral",
    },
    ("customers", "country"): {
        "Australia", "Canada", "Germany",
        "India", "UK", "USA",
    },
    ("subscriptions", "plan_type"): {
        "Enterprise", "Growth", "Starter",
    },
    ("monthly_revenue", "event_type"): {
        "recurring", "contraction", "expansion", "churn",
    },
    ("marketing_spend", "channel"): {
        "LinkedIn Ads", "Organic", "Paid Search",
        "Partner", "Referral",
    },
    ("subscription_events", "event_type"): {
        "new", "contraction", "expansion", "churn",
    },
}


def load_and_clean_table(table_name):
    """Load one raw CSV and apply its target data types."""

    path = RAW_DIR / f"{table_name}.csv"

    if not path.exists():
        raise FileNotFoundError(f"Raw dataset not found: {path}")

    df = pd.read_csv(path, keep_default_na=False)

    expected = EXPECTED_COLUMNS[table_name]

    if list(df.columns) != expected:
        raise ValueError(
            f"Unexpected columns in {path.name}. "
            f"Expected {expected}, got {list(df.columns)}"
        )

    # Convert empty end dates into genuine missing datetime values.
    if table_name == "subscriptions":
        df["end_date"] = df["end_date"].replace("", pd.NA)

    # Convert identifiers and categorical fields to strings.
    for column in STRING_COLUMNS.get(table_name, []):
        df[column] = df[column].astype("string")

    # Parse dates strictly.
    for column in DATE_COLUMNS.get(table_name, []):
        if column == "month":
            df[column] = pd.to_datetime(
                df[column] + "-01",
                format="%Y-%m-%d",
                errors="raise",
            )
        else:
            df[column] = pd.to_datetime(
                df[column],
                format="%Y-%m-%d",
                errors="raise",
            )

    # Convert integer fields strictly.
    for column in INTEGER_COLUMNS.get(table_name, []):
        numeric = pd.to_numeric(df[column], errors="raise")

        if numeric.isna().any() or (numeric % 1 != 0).any():
            raise ValueError(
                f"{table_name}.{column} contains invalid integers"
            )

        df[column] = numeric.astype("int64")

    # Convert numeric measures.
    for column in FLOAT_COLUMNS.get(table_name, []):
        df[column] = pd.to_numeric(
            df[column],
            errors="raise",
        ).astype("float64")

    # Validate categorical values.
    for (table, column), allowed in ALLOWED_CATEGORIES.items():
        if table == table_name:
            observed = set(df[column].dropna().unique())
            unexpected = observed - allowed

            if unexpected:
                raise ValueError(
                    f"Unexpected categories in "
                    f"{table_name}.{column}: {unexpected}"
                )

    return df


def validate_cleaned_tables(tables):
    """Run structural and cross-table validation checks."""

    customers = tables["customers"]
    subscriptions = tables["subscriptions"]
    revenue = tables["monthly_revenue"]
    marketing = tables["marketing_spend"]
    events = tables["subscription_events"]

    # Candidate key checks.
    unique_checks = {
        "customers.customer_id": (
            customers, ["customer_id"]
        ),
        "subscriptions.customer_id": (
            subscriptions, ["customer_id"]
        ),
        "monthly_revenue.customer_month": (
            revenue, ["customer_id", "month"]
        ),
        "marketing_spend.month_channel": (
            marketing, ["month", "channel"]
        ),
        "subscription_events.event_id": (
            events, ["event_id"]
        ),
    }

    for name, (df, columns) in unique_checks.items():
        if df.duplicated(subset=columns).any():
            raise ValueError(f"Duplicate candidate key: {name}")

    # Required fields must not be missing.
    for table_name, df in tables.items():
        nullable = {"end_date"} if table_name == "subscriptions" else set()
        required_columns = [
            col for col in df.columns if col not in nullable
        ]

        if df[required_columns].isna().any().any():
            raise ValueError(
                f"Unexpected missing values in {table_name}"
            )

    # Churn flag must be binary.
    if not subscriptions["churned"].isin([0, 1]).all():
        raise ValueError("Invalid churned values")

    # Validate subscription end-date relationship.
    active = subscriptions["churned"].eq(0)
    churned = subscriptions["churned"].eq(1)

    if not subscriptions.loc[active, "end_date"].isna().all():
        raise ValueError("Active subscriptions must have missing end_date")

    if not subscriptions.loc[churned, "end_date"].notna().all():
        raise ValueError("Churned subscriptions must have end_date")

    # Foreign key checks.
    customer_ids = set(customers["customer_id"])

    for table_name in [
        "subscriptions",
        "monthly_revenue",
        "subscription_events",
    ]:
        unmatched = (
            set(tables[table_name]["customer_id"]) - customer_ids
        )

        if unmatched:
            raise ValueError(
                f"Unmatched customer IDs in {table_name}: "
                f"{len(unmatched)}"
            )

    # Event arithmetic check.
    difference = (
        events["new_mrr"]
        - events["old_mrr"]
        - events["delta_mrr"]
    )

    if not difference.abs().le(0.01).all():
        raise ValueError("Subscription event delta arithmetic failed")

    # Validate calendar attributes against the monthly date.
    for table_name in ["monthly_revenue", "marketing_spend"]:
        df = tables[table_name]

        if not df["year"].eq(df["month"].dt.year).all():
            raise ValueError(f"Year mismatch in {table_name}")

        if not df["month_number"].eq(df["month"].dt.month).all():
            raise ValueError(f"Month number mismatch in {table_name}")

        expected_quarter = "Q" + df["month"].dt.quarter.astype(str)
        if not df["quarter"].eq(expected_quarter).all():
            raise ValueError(f"Quarter mismatch in {table_name}")

        expected_month_name = df["month"].dt.month_name()
        if not df["month_name"].eq(expected_month_name).all():
            raise ValueError(f"Month name mismatch in {table_name}")


def run_cleaning_pipeline():
    """Clean, validate, and export all five datasets."""

    table_names = list(EXPECTED_COLUMNS)

    tables = {
        name: load_and_clean_table(name)
        for name in table_names
    }

    validate_cleaned_tables(tables)

    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    for name, df in tables.items():
        output_path = PROCESSED_DIR / f"{name}.csv"

        df.to_csv(output_path, index=False)

        print(
            f"Exported {output_path} | "
            f"Rows: {len(df):,} | Columns: {len(df.columns)}"
        )

    print("\nAll cleaning and validation checks passed.")


if __name__ == "__main__":
    run_cleaning_pipeline()
