-- Day 6: Validation of core SaaS KPI analytical views
-- These checks validate row counts, MRR reconciliation,
-- annual aggregation, and customer churn/retention calculations.

-- ============================================================
-- 1. Verify expected view row counts
-- ============================================================

SELECT 'monthly_mrr_movements' AS view_name, COUNT(*) AS row_count
FROM analytics.monthly_mrr_movements

UNION ALL

SELECT 'annual_mrr_movements', COUNT(*)
FROM analytics.annual_mrr_movements

UNION ALL

SELECT 'monthly_mrr_trend', COUNT(*)
FROM analytics.monthly_mrr_trend

UNION ALL

SELECT 'monthly_customer_churn', COUNT(*)
FROM analytics.monthly_customer_churn

UNION ALL

SELECT 'monthly_customer_retention', COUNT(*)
FROM analytics.monthly_customer_retention;


-- ============================================================
-- 2. Validate monthly MRR movement reconciliation
-- ============================================================

SELECT
    COUNT(*) AS months_checked,
    COUNT(*) FILTER (
        WHERE ABS(m.net_new_mrr - t.mrr_change) > 0.01
    ) AS mismatched_months,
    MAX(ABS(m.net_new_mrr - t.mrr_change))
        AS maximum_absolute_difference
FROM analytics.monthly_mrr_movements AS m
JOIN analytics.monthly_mrr_trend AS t
    ON m.month = t.month
WHERE t.previous_month_mrr IS NOT NULL;


-- ============================================================
-- 3. Validate annual totals against monthly movements
-- ============================================================

WITH monthly_totals AS (
    SELECT
        EXTRACT(YEAR FROM month)::integer AS year,
        SUM(new_mrr) AS new_mrr,
        SUM(expansion_mrr) AS expansion_mrr,
        SUM(contraction_mrr) AS contraction_mrr,
        SUM(churned_mrr) AS churned_mrr,
        SUM(net_new_mrr) AS net_new_mrr
    FROM analytics.monthly_mrr_movements
    GROUP BY EXTRACT(YEAR FROM month)
)
SELECT
    COUNT(*) AS years_checked,
    COUNT(*) FILTER (
        WHERE ABS(a.new_mrr - m.new_mrr) > 0.01
           OR ABS(a.expansion_mrr - m.expansion_mrr) > 0.01
           OR ABS(a.contraction_mrr - m.contraction_mrr) > 0.01
           OR ABS(a.churned_mrr - m.churned_mrr) > 0.01
           OR ABS(a.net_new_mrr - m.net_new_mrr) > 0.01
    ) AS mismatched_years
FROM analytics.annual_mrr_movements AS a
JOIN monthly_totals AS m
    ON a.year = m.year;


-- ============================================================
-- 4. Validate monthly churn calculations
-- ============================================================

SELECT
    COUNT(*) AS months_checked,
    COUNT(*) FILTER (
        WHERE monthly_customer_churn_rate IS DISTINCT FROM
            ROUND(
                churned_customers * 100.0
                    / NULLIF(previous_month_customers, 0),
                2
            )
    ) AS incorrect_churn_rates
FROM analytics.monthly_customer_churn;


-- ============================================================
-- 5. Validate monthly retention calculations
-- ============================================================

SELECT
    COUNT(*) AS months_checked,
    COUNT(*) FILTER (
        WHERE retained_customers IS DISTINCT FROM
                previous_month_customers - churned_customers
           OR monthly_customer_retention_rate IS DISTINCT FROM
                ROUND(
                    (previous_month_customers - churned_customers)
                        * 100.0
                        / NULLIF(previous_month_customers, 0),
                    2
                )
    ) AS incorrect_retention_records
FROM analytics.monthly_customer_retention;


-- ============================================================
-- 6. Verify churn and retention rates complement each other
-- ============================================================

SELECT
    COUNT(*) AS months_checked,
    COUNT(*) FILTER (
        WHERE ABS(
            monthly_customer_churn_rate
            + monthly_customer_retention_rate
            - 100.00
        ) > 0.01
    ) AS mismatched_rate_pairs
FROM analytics.monthly_customer_retention
WHERE monthly_customer_churn_rate IS NOT NULL
  AND monthly_customer_retention_rate IS NOT NULL;

