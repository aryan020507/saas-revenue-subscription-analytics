from pathlib import Path

import pandas as pd


DATA_DIR = Path("data/raw")
DATASET_END = pd.Timestamp("2024-12-31")


def main():
    revenue = pd.read_csv(DATA_DIR / "monthly_revenue.csv")
    events = pd.read_csv(DATA_DIR / "subscription_events.csv")
    subscriptions = pd.read_csv(DATA_DIR / "subscriptions.csv")

    # -----------------------------------------------------
    # 1. Monthly revenue event types by year
    # -----------------------------------------------------

    revenue["month"] = pd.to_datetime(revenue["month"])

    revenue_summary = (
        revenue.groupby(
            [revenue["month"].dt.year.rename("year"), "event_type"]
        )
        .agg(
            record_count=("customer_id", "size"),
            total_mrr=("mrr", "sum"),
        )
        .reset_index()
    )

    print("\n" + "=" * 80)
    print("MONTHLY REVENUE EVENT TYPES BY YEAR")
    print("=" * 80)
    print(revenue_summary.to_string(index=False))

    # -----------------------------------------------------
    # 2. Subscription events by event year
    # -----------------------------------------------------

    events["event_date"] = pd.to_datetime(events["event_date"])

    event_summary = (
        events.groupby(
            [events["event_date"].dt.year.rename("year"), "event_type"]
        )
        .agg(
            event_count=("event_id", "size"),
            total_delta_mrr=("delta_mrr", "sum"),
        )
        .reset_index()
    )

    print("\n" + "=" * 80)
    print("SUBSCRIPTION EVENTS BY EVENT YEAR")
    print("=" * 80)
    print(event_summary.to_string(index=False))

    # -----------------------------------------------------
    # 3. Expansion and contraction event date ranges
    # -----------------------------------------------------

    print("\n" + "=" * 80)
    print("EVENT DATE RANGES BY EVENT TYPE")
    print("=" * 80)

    print(
        events.groupby("event_type")["event_date"]
        .agg(["count", "min", "max"])
        .to_string()
    )

    # -----------------------------------------------------
    # 4. Compare tenure with calendar-month date span
    # -----------------------------------------------------

    subscriptions["start_date"] = pd.to_datetime(
        subscriptions["start_date"]
    )
    subscriptions["end_date"] = pd.to_datetime(
        subscriptions["end_date"]
    )

    subscriptions["effective_end_date"] = (
        subscriptions["end_date"].fillna(DATASET_END)
    )

    subscriptions["calculated_calendar_months"] = (
        (subscriptions["effective_end_date"].dt.year
         - subscriptions["start_date"].dt.year) * 12
        + subscriptions["effective_end_date"].dt.month
        - subscriptions["start_date"].dt.month
    )

    subscriptions["tenure_difference"] = (
        subscriptions["tenure_months"]
        - subscriptions["calculated_calendar_months"]
    )

    print("\n" + "=" * 80)
    print("TENURE VS CALENDAR-MONTH DATE SPAN")
    print("=" * 80)

    print(
        subscriptions.groupby("churned")[
            ["tenure_months", "calculated_calendar_months",
             "tenure_difference"]
        ]
        .agg(["mean", "median", "min", "max"])
        .to_string()
    )

    print("\nExact tenure matches:")
    print(
        subscriptions["tenure_difference"].eq(0).value_counts().to_string()
    )

    print("\nTenure difference distribution:")
    print(
        subscriptions["tenure_difference"]
        .value_counts()
        .sort_index()
        .to_string()
    )

    print("\nSample mismatches:")
    print(
        subscriptions.loc[
            subscriptions["tenure_difference"].ne(0),
            [
                "customer_id",
                "start_date",
                "end_date",
                "churned",
                "tenure_months",
                "calculated_calendar_months",
                "tenure_difference",
            ],
        ].head(15).to_string(index=False)
    )


if __name__ == "__main__":
    main()
