from pathlib import Path

import pandas as pd


DATA_DIR = Path("data/raw")


def profile_categories(df, columns, filename):
    print(f"\n{'=' * 75}")
    print(f"CATEGORICAL DISTRIBUTIONS: {filename}")
    print("=" * 75)

    for column in columns:
        print(f"\n--- {column} ---")
        print(df[column].value_counts(dropna=False).to_string())


def profile_numerical(df, columns, filename):
    print(f"\n{'=' * 75}")
    print(f"NUMERICAL DISTRIBUTIONS: {filename}")
    print("=" * 75)

    for column in columns:
        print(f"\n--- {column} ---")
        print(df[column].describe(
            percentiles=[0.01, 0.05, 0.25, 0.50, 0.75, 0.95, 0.99]
        ).to_string())

        print(f"Zero values: {(df[column] == 0).sum():,}")
        print(f"Negative values: {(df[column] < 0).sum():,}")


def main():
    customers = pd.read_csv(DATA_DIR / "customers.csv")
    subscriptions = pd.read_csv(DATA_DIR / "subscriptions.csv")
    revenue = pd.read_csv(DATA_DIR / "monthly_revenue.csv")
    marketing = pd.read_csv(DATA_DIR / "marketing_spend.csv")
    events = pd.read_csv(DATA_DIR / "subscription_events.csv")

    profile_categories(
        customers,
        ["industry", "employee_size", "sales_rep",
         "acquisition_channel", "country"],
        "customers.csv",
    )

    profile_numerical(
        customers,
        ["lifetime_value"],
        "customers.csv",
    )

    profile_categories(
        subscriptions,
        ["plan_type", "churned", "country", "acquisition_channel"],
        "subscriptions.csv",
    )

    profile_numerical(
        subscriptions,
        ["mrr", "lifetime_value", "tenure_months"],
        "subscriptions.csv",
    )

    profile_categories(
        revenue,
        ["event_type", "year", "quarter"],
        "monthly_revenue.csv",
    )

    profile_numerical(
        revenue,
        ["mrr"],
        "monthly_revenue.csv",
    )

    profile_categories(
        marketing,
        ["channel", "year", "quarter"],
        "marketing_spend.csv",
    )

    profile_numerical(
        marketing,
        ["spend"],
        "marketing_spend.csv",
    )

    profile_categories(
        events,
        ["event_type"],
        "subscription_events.csv",
    )

    profile_numerical(
        events,
        ["old_mrr", "new_mrr", "delta_mrr"],
        "subscription_events.csv",
    )


if __name__ == "__main__":
    main()
