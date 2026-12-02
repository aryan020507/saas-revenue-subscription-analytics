-- Day 6: Cohort retention analysis
-- Retention is measured against the original signup cohort.
-- A customer is considered paying when monthly MRR > 0.
-- Checkpoints: cohort age 0, 1, 3, 6 and 12 months.

CREATE OR REPLACE VIEW analytics.cohort_retention AS
WITH cohorts AS (
    SELECT
        customer_id,
        DATE_TRUNC('month', signup_date)::date AS cohort_month
    FROM analytics.customers
),
cohort_sizes AS (
    SELECT
        cohort_month,
        COUNT(*) AS cohort_size
    FROM cohorts
    GROUP BY cohort_month
),
checkpoints AS (
    SELECT *
    FROM (VALUES (0), (1), (3), (6), (12))
        AS ages(cohort_age_months)
),
last_observed_month AS (
    SELECT MAX(month) AS max_month
    FROM analytics.monthly_revenue
),
cohort_activity AS (
    SELECT
        cs.cohort_month,
        cs.cohort_size,
        cp.cohort_age_months,
        (
            cs.cohort_month
            + cp.cohort_age_months * INTERVAL '1 month'
        )::date AS observation_month,
        COUNT(*) FILTER (
            WHERE mr.mrr > 0
        ) AS paying_customers
    FROM cohort_sizes cs
    CROSS JOIN checkpoints cp
    CROSS JOIN last_observed_month lom
    LEFT JOIN cohorts c
        ON c.cohort_month = cs.cohort_month
    LEFT JOIN analytics.monthly_revenue mr
        ON mr.customer_id = c.customer_id
        AND mr.month = (
            cs.cohort_month
            + cp.cohort_age_months * INTERVAL '1 month'
        )::date
    WHERE (
        cs.cohort_month
        + cp.cohort_age_months * INTERVAL '1 month'
    )::date <= lom.max_month
    GROUP BY
        cs.cohort_month,
        cs.cohort_size,
        cp.cohort_age_months
)
SELECT
    cohort_month,
    cohort_size,
    cohort_age_months,
    observation_month,
    paying_customers,
    ROUND(
        paying_customers * 100.0 / cohort_size,
        2
    ) AS retention_percentage
FROM cohort_activity;
