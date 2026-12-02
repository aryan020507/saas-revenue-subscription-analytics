
-- Day 6: Core SaaS KPI analytical views
-- These views support MRR, growth, customer churn and retention analysis.
--
-- Dependencies:
--   monthly_mrr_movements -> annual_mrr_movements
--   monthly_customer_churn -> monthly_customer_retention
--
-- Assumptions:
--   Paying customer: monthly MRR > 0.
--   MRR movements require consecutive monthly observations.
--   First positive MRR observation is classified as new MRR.
--   January 2022 opening MRR is therefore included in new MRR.

-- ============================================================
-- 1. Monthly MRR movements
-- ============================================================

CREATE OR REPLACE VIEW analytics.monthly_mrr_movements AS
WITH customer_history AS (
    SELECT
        customer_id,
        month,
        mrr,
        LAG(month) OVER (
            PARTITION BY customer_id
            ORDER BY month
        ) AS previous_month,
        LAG(mrr) OVER (
            PARTITION BY customer_id
            ORDER BY month
        ) AS previous_mrr
    FROM analytics.monthly_revenue
),
customer_movements AS (
    SELECT
        month,
        CASE
            WHEN previous_mrr IS NULL AND mrr > 0
                THEN mrr
            ELSE 0
        END AS new_mrr,
        CASE
            WHEN previous_month = (month - INTERVAL '1 month')::date
                AND previous_mrr > 0
                AND mrr > previous_mrr
                THEN mrr - previous_mrr
            ELSE 0
        END AS expansion_mrr,
        CASE
            WHEN previous_month = (month - INTERVAL '1 month')::date
                AND previous_mrr > mrr
                AND mrr > 0
                THEN previous_mrr - mrr
            ELSE 0
        END AS contraction_mrr,
        CASE
            WHEN previous_month = (month - INTERVAL '1 month')::date
                AND previous_mrr > 0
                AND mrr = 0
                THEN previous_mrr
            ELSE 0
        END AS churned_mrr
    FROM customer_history
)
SELECT
    month,
    SUM(new_mrr) AS new_mrr,
    SUM(expansion_mrr) AS expansion_mrr,
    SUM(contraction_mrr) AS contraction_mrr,
    SUM(churned_mrr) AS churned_mrr,
    SUM(new_mrr)
        + SUM(expansion_mrr)
        - SUM(contraction_mrr)
        - SUM(churned_mrr) AS net_new_mrr
FROM customer_movements
GROUP BY month;


-- ============================================================
-- 2. Annual MRR movements
-- ============================================================

CREATE OR REPLACE VIEW analytics.annual_mrr_movements AS
SELECT
    EXTRACT(YEAR FROM month)::integer AS year,
    SUM(new_mrr) AS new_mrr,
    SUM(expansion_mrr) AS expansion_mrr,
    SUM(contraction_mrr) AS contraction_mrr,
    SUM(churned_mrr) AS churned_mrr,
    SUM(net_new_mrr) AS net_new_mrr
FROM analytics.monthly_mrr_movements
GROUP BY EXTRACT(YEAR FROM month)
ORDER BY EXTRACT(YEAR FROM month)::integer;


-- ============================================================
-- 3. Monthly MRR trend and growth
-- ============================================================

CREATE OR REPLACE VIEW analytics.monthly_mrr_trend AS
WITH monthly_metrics AS (
    SELECT
        month,
        SUM(mrr) AS total_mrr,
        COUNT(DISTINCT customer_id)
            FILTER (WHERE mrr > 0) AS paying_customers,
        ROUND(
            AVG(mrr) FILTER (WHERE mrr > 0),
            2
        ) AS average_customer_mrr
    FROM analytics.monthly_revenue
    GROUP BY month
),
monthly_growth AS (
    SELECT
        month,
        total_mrr,
        paying_customers,
        average_customer_mrr,
        LAG(total_mrr) OVER (
            ORDER BY month
        ) AS previous_month_mrr
    FROM monthly_metrics
)
SELECT
    month,
    total_mrr,
    paying_customers,
    average_customer_mrr,
    previous_month_mrr,
    total_mrr - previous_month_mrr AS mrr_change,
    ROUND(
        (total_mrr - previous_month_mrr)
            / NULLIF(previous_month_mrr, 0) * 100,
        2
    ) AS mrr_growth_percentage
FROM monthly_growth;


-- ============================================================
-- 4. Monthly customer churn
-- ============================================================

CREATE OR REPLACE VIEW analytics.monthly_customer_churn AS
WITH customer_history AS (
    SELECT
        customer_id,
        month,
        mrr,
        event_type,
        LAG(month) OVER (
            PARTITION BY customer_id
            ORDER BY month
        ) AS previous_month,
        LAG(mrr) OVER (
            PARTITION BY customer_id
            ORDER BY month
        ) AS previous_mrr
    FROM analytics.monthly_revenue
),
monthly_customer_metrics AS (
    SELECT
        month,
        COUNT(DISTINCT customer_id)
            FILTER (WHERE mrr > 0) AS paying_customers,
        COUNT(DISTINCT customer_id)
            FILTER (
                WHERE event_type = 'churn'
                    AND mrr = 0
                    AND previous_month =
                        (month - INTERVAL '1 month')::date
                    AND previous_mrr > 0
            ) AS churned_customers
    FROM customer_history
    GROUP BY month
),
monthly_churn AS (
    SELECT
        month,
        churned_customers,
        LAG(paying_customers) OVER (
            ORDER BY month
        ) AS previous_month_customers
    FROM monthly_customer_metrics
)
SELECT
    month,
    previous_month_customers,
    churned_customers,
    ROUND(
        churned_customers * 100.0
            / NULLIF(previous_month_customers, 0),
        2
    ) AS monthly_customer_churn_rate
FROM monthly_churn;


-- ============================================================
-- 5. Monthly customer retention
-- ============================================================

CREATE OR REPLACE VIEW analytics.monthly_customer_retention AS
SELECT
    month,
    previous_month_customers,
    churned_customers,
    previous_month_customers - churned_customers
        AS retained_customers,
    monthly_customer_churn_rate,
    ROUND(
        (previous_month_customers - churned_customers)
            * 100.0
            / NULLIF(previous_month_customers, 0),
        2
    ) AS monthly_customer_retention_rate
FROM analytics.monthly_customer_churn;
