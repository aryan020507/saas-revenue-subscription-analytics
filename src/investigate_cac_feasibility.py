from pathlib import Path

import pandas as pd


DATA_DIR = Path("data/raw")


def main():
    customers = pd.read_csv(DATA_DIR / "customers.csv")
    marketing = pd.read_csv(DATA_DIR / "marketing_spend.csv")

    customers["signup_date"] = pd.to_datetime(customers["signup_date"])
    marketing["month"] = pd.to_datetime(marketing["month"])

    # Derive monthly signups by acquisition channel.
    customers["month"] = (
        customers["signup_date"].dt.to_period("M").dt.to_timestamp()
    )

    signups = (
        customers.groupby(["month", "acquisition_channel"])
        .size()
        .rename("new_signups")
        .reset_index()
        .rename(columns={"acquisition_channel": "channel"})
    )

    # Compare monthly signups with marketing spend.
    comparison = marketing[
        ["month", "channel", "spend"]
    ].merge(
        signups,
        on=["month", "channel"],
        how="left",
        validate="one_to_one",
    )

    comparison["new_signups"] = (
        comparison["new_signups"].fillna(0).astype(int)
    )

    comparison["implied_cac"] = (
        comparison["spend"]
        .div(comparison["new_signups"].where(
            comparison["new_signups"] > 0
        ))
    )

    print("\n" + "=" * 85)
    print("MARKETING SPEND VS MONTHLY SIGNUPS")
    print("=" * 85)

    print(
        comparison.sort_values(["month", "channel"])
        .to_string(index=False)
    )

    print("\n" + "=" * 85)
    print("CHANNEL-LEVEL AGGREGATION")
    print("=" * 85)

    channel_summary = (
        comparison.groupby("channel")
        .agg(
            total_spend=("spend", "sum"),
            total_signups=("new_signups", "sum"),
            months_without_signups=(
                "new_signups", lambda x: (x == 0).sum()
            ),
            months_covered=("month", "nunique"),
        )
    )

    channel_summary["implied_cac"] = (
        channel_summary["total_spend"]
        / channel_summary["total_signups"].where(
            channel_summary["total_signups"] > 0
        )
    )

    print(channel_summary.to_string())

    print("\n" + "=" * 85)
    print("YEARLY CHANNEL-LEVEL AGGREGATION")
    print("=" * 85)

    comparison["year"] = comparison["month"].dt.year

    yearly_summary = (
        comparison.groupby(["year", "channel"])
        .agg(
            total_spend=("spend", "sum"),
            total_signups=("new_signups", "sum"),
        )
        .reset_index()
    )

    yearly_summary["implied_cac"] = (
        yearly_summary["total_spend"]
        / yearly_summary["total_signups"].where(
            yearly_summary["total_signups"] > 0
        )
    )

    print(yearly_summary.to_string(index=False))

    print("\n" + "=" * 85)
    print("RECONCILIATION CHECKS")
    print("=" * 85)

    print("Total customers:", len(customers))
    print("Total derived signups:", signups["new_signups"].sum())
    print("Marketing rows:", len(marketing))
    print("Comparison rows:", len(comparison))
    print("Rows with zero signups:", (comparison["new_signups"] == 0).sum())
    print("Rows with missing spend:", comparison["spend"].isna().sum())


if __name__ == "__main__":
    main()
