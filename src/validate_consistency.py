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

    for df, columns in [
        (customers, ["signup_date"]),
        (subscriptions, ["start_date", "end_date"]),
        (events, ["event_date"]),
    ]:
        for column in columns:
            df[column] = pd.to_datetime(df[column], errors="coerce")

    revenue["month"] = pd.to_datetime(
        revenue["month"], format="%Y-%m"
    )

    print("=" * 75)
    print("1. CUSTOMER AND SUBSCRIPTION DATE CONSISTENCY")
    print("=" * 75)

    date_comparison = customers[
        ["customer_id", "signup_date"]
    ].merge(
        subscriptions[["customer_id", "start_date"]],
        on="customer_id",
        validate="one_to_one",
    )

    mismatches = (
        date_comparison["signup_date"] != date_comparison["start_date"]
    )

    print(f"Signup/start date mismatches: {mismatches.sum():,}")

    print("\nCustomer and subscription attribute consistency:")

    for customer_col, subscription_col in [
        ("country", "country"),
        ("acquisition_channel", "acquisition_channel"),
        ("lifetime_value", "lifetime_value"),
    ]:
        customer_values = customers[
            ["customer_id", customer_col]
        ].rename(columns={customer_col: "customer_value"})

        subscription_values = subscriptions[
            ["customer_id", subscription_col]
        ].rename(columns={subscription_col: "subscription_value"})

        comparison = customer_values.merge(
            subscription_values,
            on="customer_id",
            validate="one_to_one",
        )

        different = (
            comparison["customer_value"]
            != comparison["subscription_value"]
        )

        print(f"{customer_col}: {different.sum():,} mismatches")

    print("\n" + "=" * 75)
    print("2. INITIAL SUBSCRIPTION EVENT VALIDATION")
    print("=" * 75)

    new_events = events[events["event_type"] == "new"]

    new_counts = new_events.groupby("customer_id").size()

    print(f"Total new events: {len(new_events):,}")
    print(f"Customers with no new event: "
          f"{len(set(customers.customer_id) - set(new_counts.index)):,}")
    print(f"Customers with multiple new events: "
          f"{(new_counts > 1).sum():,}")

    print("\n" + "=" * 75)
    print("\n" + "=" * 75)
    print("3. CUSTOMER EVENT CHRONOLOGY")
    print("=" * 75)

    events = events.sort_values(
        ["customer_id", "event_date", "event_id"]
    ).copy()

    grouped = events.groupby("customer_id")

    events["previous_new_mrr"] = grouped["new_mrr"].shift(1)
    events["previous_event_date"] = grouped["event_date"].shift(1)
    events["previous_event_type"] = grouped["event_type"].shift(1)
    events["previous_event_id"] = grouped["event_id"].shift(1)

    events["chain_difference"] = (
        events["old_mrr"] - events["previous_new_mrr"]
    ).abs()

    mismatch_mask = (
        events["previous_new_mrr"].notna()
        & (events["chain_difference"] > 0.01)
    )

    mismatches = events[mismatch_mask].copy()

    print(f"Subsequent events: {events['previous_new_mrr'].notna().sum():,}")
    print(f"MRR chain mismatches above 0.01: {len(mismatches):,}")

    same_day = (
        mismatches["event_date"] == mismatches["previous_event_date"]
    )

    print(f"Mismatches following an event on the same date: "
          f"{same_day.sum():,}")

    print("\nMismatch counts by event transition:")
    print(
        mismatches.groupby(
            ["previous_event_type", "event_type"]
        ).size().to_string()
    )

    print("\nFirst 20 mismatched event records:")

    columns_to_show = [
        "customer_id",
        "previous_event_id",
        "previous_event_date",
        "previous_event_type",
        "previous_new_mrr",
        "event_id",
        "event_date",
        "event_type",
        "old_mrr",
        "new_mrr",
        "chain_difference",
    ]

    print(
        mismatches[columns_to_show]
        .head(20)
        .to_string(index=False)
    )

    
    print("\n" + "=" * 75)
    print("4. FINAL MONTHLY MRR VS SUBSCRIPTION MRR")
    print("=" * 75)

    latest_revenue = (
        revenue.sort_values("month")
        .groupby("customer_id")
        .tail(1)[["customer_id", "month", "mrr"]]
    )

    comparison = latest_revenue.merge(
        subscriptions[["customer_id", "mrr"]],
        on="customer_id",
        suffixes=("_revenue", "_subscription"),
        validate="one_to_one",
    )

    difference = (
        comparison["mrr_revenue"]
        - comparison["mrr_subscription"]
    ).abs()

    print(f"Customers compared: {len(comparison):,}")
    print(f"MRR mismatches above 0.01: "
          f"{(difference > 0.01).sum():,}")
    print(f"Maximum absolute difference: {difference.max():.4f}")

    print("\n" + "=" * 75)
    print("5. MONTHLY REVENUE VS SUBSCRIPTION DATE BOUNDS")
    print("=" * 75)

    bounds = revenue.merge(
        subscriptions[
            ["customer_id", "start_date", "end_date"]
        ],
        on="customer_id",
        validate="many_to_one",
    )

    before_start = bounds["month"] < (
        bounds["start_date"].dt.to_period("M").dt.to_timestamp()
    )

    after_end = (
        bounds["end_date"].notna()
        & (
            bounds["month"]
            > bounds["end_date"].dt.to_period("M").dt.to_timestamp()
        )
    )

    print(f"Revenue months before subscription start: "
          f"{before_start.sum():,}")
    print(f"Revenue months after subscription end: "
          f"{after_end.sum():,}")

    print("\n" + "=" * 75)
    print("6. MARKETING MONTH-CHANNEL COVERAGE")
    print("=" * 75)

    expected_months = revenue["month"].nunique()
    expected_channels = customers["acquisition_channel"].nunique()

    expected_combinations = expected_months * expected_channels

    actual_combinations = marketing[
        ["month", "channel"]
    ].drop_duplicates().shape[0]

    print(f"Distinct months: {expected_months}")
    print(f"Distinct customer acquisition channels: "
          f"{expected_channels}")
    print(f"Expected combinations: {expected_combinations}")
    print(f"Actual combinations: {actual_combinations}")
    print(f"Missing combinations: "
          f"{expected_combinations - actual_combinations:,}")

    print("\nMarketing channels without customer acquisition records:")
    print(sorted(
        set(marketing["channel"])
        - set(customers["acquisition_channel"])
    ))


if __name__ == "__main__":
    main()
