from pathlib import Path

import pandas as pd


DATA_DIR = Path("data/raw")


def main():
    customers = pd.read_csv(DATA_DIR / "customers.csv")
    subscriptions = pd.read_csv(DATA_DIR / "subscriptions.csv")
    revenue = pd.read_csv(DATA_DIR / "monthly_revenue.csv")

    # ---------------------------------------------------------
    # 1. Monthly revenue aggregation
    # ---------------------------------------------------------

    revenue["month"] = pd.to_datetime(revenue["month"])

    monthly = (
        revenue.groupby("month")
        .agg(
            total_mrr=("mrr", "sum"),
            customer_records=("customer_id", "size"),
            unique_customers=("customer_id", "nunique"),
            zero_mrr_records=("mrr", lambda x: (x == 0).sum()),
        )
        .sort_index()
    )

    print("\n" + "=" * 85)
    print("MONTHLY REVENUE AGGREGATION")
    print("=" * 85)
    print(monthly.to_string())

    # ---------------------------------------------------------
    # 2. Monthly revenue by event type
    # ---------------------------------------------------------

    event_summary = (
        revenue.pivot_table(
            index="month",
            columns="event_type",
            values="mrr",
            aggfunc="sum",
            fill_value=0,
        )
        .sort_index()
    )

    print("\n" + "=" * 85)
    print("MONTHLY MRR BY EVENT TYPE")
    print("=" * 85)
    print(event_summary.to_string())

    # ---------------------------------------------------------
    # 3. Customer-level revenue totals vs lifetime_value
    # ---------------------------------------------------------

    customer_revenue = (
        revenue.groupby("customer_id")
        .agg(
            revenue_record_count=("mrr", "size"),
            summed_monthly_mrr=("mrr", "sum"),
            average_monthly_mrr=("mrr", "mean"),
        )
    )

    comparison = customers[
        ["customer_id", "lifetime_value", "signup_date"]
    ].merge(
        customer_revenue,
        on="customer_id",
        how="left",
        validate="one_to_one",
    )

    comparison["ltv_minus_summed_mrr"] = (
        comparison["lifetime_value"]
        - comparison["summed_monthly_mrr"]
    )

    print("\n" + "=" * 85)
    print("LIFETIME VALUE VS SUMMED MONTHLY MRR")
    print("=" * 85)

    print(
        comparison[
            [
                "lifetime_value",
                "summed_monthly_mrr",
                "average_monthly_mrr",
                "revenue_record_count",
                "ltv_minus_summed_mrr",
            ]
        ].describe().to_string()
    )

    print(
        "\nExact LTV / summed MRR matches:",
        (
            comparison["lifetime_value"]
            - comparison["summed_monthly_mrr"]
        ).abs().lt(0.01).sum(),
    )

    print("\nSample customers:")
    print(comparison.head(10).to_string(index=False))

    # ---------------------------------------------------------
    # 4. Tenure vs subscription date span
    # ---------------------------------------------------------

    subscriptions["start_date"] = pd.to_datetime(
        subscriptions["start_date"]
    )
    subscriptions["end_date"] = pd.to_datetime(
        subscriptions["end_date"]
    )

    subscriptions["date_span_days"] = (
        subscriptions["end_date"]
        - subscriptions["start_date"]
    ).dt.days

    print("\n" + "=" * 85)
    print("TENURE VS SUBSCRIPTION DATE SPAN")
    print("=" * 85)

    print(
        subscriptions[
            ["tenure_months", "date_span_days", "churned"]
        ].describe().to_string()
    )

    print("\nTenure by churn status:")
    print(
        subscriptions.groupby("churned")["tenure_months"]
        .agg(["count", "mean", "median", "min", "max"])
        .to_string()
    )

    print("\nZero-month tenure by churn status:")
    print(
        pd.crosstab(
            subscriptions["churned"],
            subscriptions["tenure_months"].eq(0),
            rownames=["churned"],
            colnames=["zero_month_tenure"],
        ).to_string()
    )


if __name__ == "__main__":
    main()
