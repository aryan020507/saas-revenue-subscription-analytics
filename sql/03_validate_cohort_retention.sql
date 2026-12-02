-- Validate cohort retention view calculations and business rules.

SELECT
    COUNT(*) AS total_records,
    COUNT(*) FILTER (
        WHERE retention_percentage <>
            ROUND(paying_customers * 100.0 / cohort_size, 2)
    ) AS incorrect_retention_records,
    COUNT(*) FILTER (
        WHERE paying_customers > cohort_size
    ) AS invalid_paying_counts,
    COUNT(*) FILTER (
        WHERE retention_percentage < 0
           OR retention_percentage > 100
    ) AS invalid_retention_percentages
FROM analytics.cohort_retention;
