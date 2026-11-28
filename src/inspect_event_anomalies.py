from pathlib import Path

import pandas as pd


DATA_DIR = Path("data/raw")


def main():
    events = pd.read_csv(DATA_DIR / "subscription_events.csv")
    subscriptions = pd.read_csv(DATA_DIR / "subscriptions.csv")

    events["event_date"] = pd.to_datetime(events["event_date"])
    subscriptions["start_date"] = pd.to_datetime(subscriptions["start_date"])
    subscriptions["end_date"] = pd.to_datetime(subscriptions["end_date"])

    events = events.merge(
        subscriptions[
            ["customer_id", "start_date", "end_date", "mrr"]
        ],
        on="customer_id",
        validate="many_to_one",
    )

    print("=" * 75)
    print("1. EVENT DATE VS SUBSCRIPTION DATES")
    print("=" * 75)

    before_start = events["event_date"] < events["start_date"]
    after_end = (
        events["end_date"].notna()
        & (events["event_date"] > events["end_date"])
    )

    print(f"Events before subscription start: {before_start.sum():,}")
    print(f"Events after subscription end: {after_end.sum():,}")

    print("\nNew events vs subscription start dates:")

    new_events = events[events["event_type"] == "new"]

    print(f"New events: {len(new_events):,}")
    print(
        "New event dates differing from subscription start: "
        f"{(new_events['event_date'] != new_events['start_date']).sum():,}"
    )

    print("\n" + "=" * 75)
    print("2. EVENT ID ORDER VS EVENT DATE ORDER")
    print("=" * 75)

    by_id = events.sort_values(["customer_id", "event_id"]).copy()

    by_id["previous_date"] = (
        by_id.groupby("customer_id")["event_date"].shift(1)
    )

    date_reversals = (
        by_id["previous_date"].notna()
        & (by_id["event_date"] < by_id["previous_date"])
    )

    print(
        "Event date reversals when ordered by event_id: "
        f"{date_reversals.sum():,}"
    )

    print("\n" + "=" * 75)
    print("3. MRR CHAIN CHECK IN EVENT ID ORDER")
    print("=" * 75)

    by_id["previous_new_mrr"] = (
        by_id.groupby("customer_id")["new_mrr"].shift(1)
    )

    by_id["chain_difference"] = (
        by_id["old_mrr"] - by_id["previous_new_mrr"]
    ).abs()

    chain_mismatch = (
        by_id["previous_new_mrr"].notna()
        & (by_id["chain_difference"] > 0.01)
    )

    print(
        "MRR chain mismatches in event_id order: "
        f"{chain_mismatch.sum():,}"
    )

    print("\n" + "=" * 75)
    print("4. DETAILED RECORDS FOR TWO EXAMPLE CUSTOMERS")
    print("=" * 75)

    for customer_id in ["CUST_00018", "CUST_00019"]:
        customer_events = events[
            events["customer_id"] == customer_id
        ].sort_values("event_id")

        customer_subscription = subscriptions[
            subscriptions["customer_id"] == customer_id
        ].iloc[0]

        print(f"\n{customer_id}")
        print(f"Subscription start: {customer_subscription['start_date']}")
        print(f"Subscription end: {customer_subscription['end_date']}")
        print(f"Current subscription MRR: {customer_subscription['mrr']}")

        print(
            customer_events[
                [
                    "event_id",
                    "event_date",
                    "event_type",
                    "old_mrr",
                    "new_mrr",
                    "delta_mrr",
                ]
            ].to_string(index=False)
        )


if __name__ == "__main__":
    main()
