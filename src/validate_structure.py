from pathlib import Path

import pandas as pd


DATA_DIR = Path("data/raw")


def load_data():
    return {
        "customers": pd.read_csv(DATA_DIR / "customers.csv"),
        "subscriptions": pd.read_csv(DATA_DIR / "subscriptions.csv"),
        "monthly_revenue": pd.read_csv(DATA_DIR / "monthly_revenue.csv"),
        "marketing_spend": pd.read_csv(DATA_DIR / "marketing_spend.csv"),
        "subscription_events": pd.read_csv(DATA_DIR / "subscription_events.csv"),
    }


def check_unique_key(df, columns, table_name):
    duplicates = df.duplicated(subset=columns).sum()

    print(f"\n{table_name}: {columns}")
    print(f"Duplicate key combinations: {duplicates:,}")


def check_date_range(df, column, table_name):
    dates = pd.to_datetime(df[column], errors="coerce")

    print(f"\n{table_name}.{column}")
    print(f"Invalid dates: {dates.isna().sum():,}")
    print(f"Earliest date: {dates.min()}")
    print(f"Latest date: {dates.max()}")


def main():
    data = load_data()

    print("=" * 75)
    print("1. CANDIDATE KEY VALIDATION")
    print("=" * 75)

    check_unique_key(data["customers"], ["customer_id"], "customers")
    check_unique_key(data["subscriptions"], ["customer_id"], "subscriptions")
    check_unique_key(
        data["monthly_revenue"],
        ["customer_id", "month"],
        "monthly_revenue",
    )
    check_unique_key(
        data["marketing_spend"],
        ["month", "channel"],
        "marketing_spend",
    )
    check_unique_key(
        data["subscription_events"],
        ["event_id"],
        "subscription_events",
    )

    print("\n" + "=" * 75)
    print("2. CUSTOMER RELATIONSHIP VALIDATION")
    print("=" * 75)

    customer_ids = set(data["customers"]["customer_id"])

    for name in ["subscriptions", "monthly_revenue", "subscription_events"]:
        ids = set(data[name]["customer_id"])
        unmatched = ids - customer_ids

        print(f"\n{name}")
        print(f"Distinct customer IDs: {len(ids):,}")
        print(f"IDs not found in customers: {len(unmatched):,}")

    print("\n" + "=" * 75)
    print("3. DATE RANGE VALIDATION")
    print("=" * 75)

    date_columns = {
        "customers": ["signup_date"],
        "subscriptions": ["start_date", "end_date"],
        "subscription_events": ["event_date"],
    }

    for table, columns in date_columns.items():
        for column in columns:
            check_date_range(data[table], column, table)

    print("\nMonthly revenue month range:")
    revenue_months = pd.to_datetime(
        data["monthly_revenue"]["month"],
        format="%Y-%m",
        errors="coerce",
    )
    print(f"Invalid months: {revenue_months.isna().sum():,}")
    print(f"Earliest month: {revenue_months.min()}")
    print(f"Latest month: {revenue_months.max()}")

    print("\nMarketing spend month range:")
    marketing_months = pd.to_datetime(
        data["marketing_spend"]["month"],
        format="%Y-%m",
        errors="coerce",
    )
    print(f"Invalid months: {marketing_months.isna().sum():,}")
    print(f"Earliest month: {marketing_months.min()}")
    print(f"Latest month: {marketing_months.max()}")

    print("\n" + "=" * 75)
    print("4. DISTINCT CATEGORY VALUES")
    print("=" * 75)

    category_columns = {
        "customers": [
            "industry",
            "employee_size",
            "acquisition_channel",
            "country",
        ],
        "subscriptions": ["plan_type", "churned"],
        "monthly_revenue": ["event_type"],
        "marketing_spend": ["channel"],
        "subscription_events": ["event_type"],
    }

    for table, columns in category_columns.items():
        for column in columns:
            values = sorted(data[table][column].dropna().unique().tolist())
            print(f"\n{table}.{column}:")
            print(values)

    print("\n" + "=" * 75)
    print("5. NUMERICAL VALUE CHECKS")
    print("=" * 75)

    for table, column in [
        ("subscriptions", "mrr"),
        ("monthly_revenue", "mrr"),
        ("marketing_spend", "spend"),
        ("subscription_events", "old_mrr"),
        ("subscription_events", "new_mrr"),
        ("subscription_events", "delta_mrr"),
    ]:
        series = data[table][column]

        print(f"\n{table}.{column}")
        print(f"Zero values: {(series == 0).sum():,}")
        print(f"Negative values: {(series < 0).sum():,}")


if __name__ == "__main__":
    main()
