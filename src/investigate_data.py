from pathlib import Path

import pandas as pd


DATA_DIR = Path("data/raw")


def load_data():
    return {
        name: pd.read_csv(DATA_DIR / f"{name}.csv")
        for name in [
            "customers",
            "subscriptions",
            "monthly_revenue",
            "marketing_spend",
            "subscription_events",
        ]
    }


def main():
    data = load_data()

    customers = data["customers"]
    subscriptions = data["subscriptions"]
    revenue = data["monthly_revenue"]
    marketing = data["marketing_spend"]
    events = data["subscription_events"]

    # Parse dates without confusing missing values with invalid dates.
    for column in ["start_date", "end_date"]:
        subscriptions[column] = pd.to_datetime(
            subscriptions[column], errors="coerce"
        )

    subscriptions["churned"] = subscriptions["churned"].astype(int)

    print("=" * 75)
    print("1. SUBSCRIPTION STATUS AND END DATE")
    print("=" * 75)

    print("\nChurn flag distribution:")
    print(subscriptions["churned"].value_counts(dropna=False).sort_index())

    print("\nChurn flag vs end date:")
    print(pd.crosstab(
        subscriptions["churned"],
        subscriptions["end_date"].isna(),
        rownames=["churned"],
        colnames=["end_date_missing"],
        margins=True,
    ))

    print("\nChurn flag vs zero MRR:")
    print(pd.crosstab(
        subscriptions["churned"],
        subscriptions["mrr"].eq(0),
        rownames=["churned"],
        colnames=["mrr_is_zero"],
        margins=True,
    ))

    print("\nMissing end dates:")
    print(f"Missing: {subscriptions['end_date'].isna().sum():,}")

    print("\nInvalid non-empty end dates:")
    raw_end_dates = pd.read_csv(DATA_DIR / "subscriptions.csv")["end_date"]
    invalid_end_dates = (
        raw_end_dates.notna()
        & raw_end_dates.astype(str).str.strip().ne("")
        & pd.to_datetime(raw_end_dates, errors="coerce").isna()
    )
    print(f"Invalid: {invalid_end_dates.sum():,}")

    print("\nStart date after end date:")
    invalid_order = (
        subscriptions["end_date"].notna()
        & (subscriptions["start_date"] > subscriptions["end_date"])
    )
    print(f"Count: {invalid_order.sum():,}")

    print("\n" + "=" * 75)
    print("2. MRR ZERO VALUES BY EVENT TYPE")
    print("=" * 75)

    print("\nMonthly revenue event type counts:")
    print(revenue["event_type"].value_counts(dropna=False))

    print("\nMonthly revenue event type vs zero MRR:")
    print(pd.crosstab(
        revenue["event_type"],
        revenue["mrr"].eq(0),
        margins=True,
    ))

    print("\n" + "=" * 75)
    print("3. SUBSCRIPTION EVENT ANALYSIS")
    print("=" * 75)

    print("\nEvent type counts:")
    print(events["event_type"].value_counts(dropna=False))

    print("\nOld MRR zero values by event type:")
    print(events.assign(old_mrr_zero=events["old_mrr"].eq(0))
          .groupby("event_type")["old_mrr_zero"]
          .agg(["count", "sum"]))

    print("\nNew MRR zero values by event type:")
    print(events.assign(new_mrr_zero=events["new_mrr"].eq(0))
          .groupby("event_type")["new_mrr_zero"]
          .agg(["count", "sum"]))

    print("\nDelta MRR arithmetic validation:")
    difference = (
        events["new_mrr"] - events["old_mrr"] - events["delta_mrr"]
    ).abs()

    print(f"Non-zero differences above 0.01: {(difference > 0.01).sum():,}")
    print(f"Maximum absolute difference: {difference.max():.6f}")

    print("\nNegative delta MRR by event type:")
    print(events.assign(negative_delta=events["delta_mrr"] < 0)
          .groupby("event_type")["negative_delta"]
          .agg(["count", "sum"]))

    print("\n" + "=" * 75)
    print("4. MONTHLY REVENUE COVERAGE")
    print("=" * 75)

    revenue["month"] = pd.to_datetime(
        revenue["month"], format="%Y-%m", errors="coerce"
    )

    monthly_counts = revenue.groupby("month").size()

    print("\nRecords per month:")
    print(monthly_counts.to_string())

    print(f"\nNumber of distinct months: {monthly_counts.size}")
    print(f"Minimum records in a month: {monthly_counts.min()}")
    print(f"Maximum records in a month: {monthly_counts.max()}")

    print("\n" + "=" * 75)
    print("5. CUSTOMER AND SUBSCRIPTION LTV COMPARISON")
    print("=" * 75)

    comparison = customers[
        ["customer_id", "lifetime_value"]
    ].merge(
        subscriptions[["customer_id", "lifetime_value"]],
        on="customer_id",
        suffixes=("_customer", "_subscription"),
        validate="one_to_one",
    )

    difference = (
        comparison["lifetime_value_customer"]
        - comparison["lifetime_value_subscription"]
    ).abs()

    print(f"Customer LTV average: {comparison['lifetime_value_customer'].mean():,.2f}")
    print(f"Subscription LTV average: {comparison['lifetime_value_subscription'].mean():,.2f}")
    print(f"Different LTV values: {(difference > 0.01).sum():,}")
    print(f"Maximum LTV difference: {difference.max():,.2f}")


if __name__ == "__main__":
    main()
