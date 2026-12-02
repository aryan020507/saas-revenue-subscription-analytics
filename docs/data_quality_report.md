# Initial Data Quality Report

## 1. Scope

This report records the initial structural and cross-table validation
of the five raw CSV files from the RevenuePulse – SaaS Revenue
Intelligence dataset.

The audit is exploratory. No raw data has been modified, cleaned, or
transformed.

## 2. Dataset Inventory

| File | Rows | Columns |
|---|---:|---:|
| customers.csv | 5,000 | 9 |
| subscriptions.csv | 5,000 | 10 |
| monthly_revenue.csv | 68,490 | 8 |
| marketing_spend.csv | 180 | 7 |
| subscription_events.csv | 10,706 | 7 |

## 3. Structural Findings

- No exact duplicate rows were detected in any of the five files.
- No missing values were detected in customers, monthly revenue,
  marketing spend, or subscription events.
- The subscriptions table contains 3,374 missing end_date values.
- These missing end dates correspond exactly to records with
  churned = 0 and positive MRR.
- No malformed non-empty subscription end dates were detected.
- No subscription start dates occur after their corresponding end dates.
- Candidate keys tested were unique:
  - customers.customer_id
  - subscriptions.customer_id
  - monthly_revenue(customer_id, month)
  - marketing_spend(month, channel)
  - subscription_events.event_id

## 4. Relationship Findings

- All subscription customer IDs match the customer master.
- All monthly revenue customer IDs match the customer master.
- All subscription event customer IDs match the customer master.
- Customers and subscriptions have matching signup/start dates.
- Country, acquisition channel, and lifetime value match between
  customers and subscriptions for all 5,000 records.
- Every customer has exactly one initial new subscription event.
- No customer has multiple new events.

These findings describe the observed dataset and should not be
interpreted as universal SaaS business rules.

## 5. Revenue and Subscription Consistency

- The latest monthly revenue MRR for each of the 5,000 customers
  matches the corresponding subscriptions.mrr value.
- No monthly revenue records occur before the subscription start month.
- No monthly revenue records occur after the subscription end month.
- Monthly revenue MRR contains 1,626 zero values, all associated with
  churn event records.
- No negative MRR values were found in the subscription or monthly
  revenue tables.
- Subscription event delta_mrr equals new_mrr minus old_mrr for all
  inspected records, within the tested numerical tolerance.
- Negative event MRR changes occur in churn and contraction events.

## 6. Subscription Event Date Inconsistency

A significant issue was identified in subscription_events.csv.

Findings:

- 248 events occur before the corresponding subscription start date.
- These events belong to 248 distinct customers.
- All 248 are expansion or contraction events:
  - Contraction: 129
  - Expansion: 119
- No new events occur before subscription start dates.
- The early event dates range from 1 to 26 days before subscription
  start, with a median of 14 days.
- No events occur after the corresponding subscription end date.

### Event ordering investigation

Sorting events by customer_id and event_id produces zero MRR
transition-chain mismatches.

Sorting by customer_id, event_date, and event_id produces 383
MRR transition-chain mismatches.

This indicates that event ID order preserves the observed MRR
transition sequence, while event dates do not consistently represent
that sequence.

The 248 early-dated events also explain why chronological ordering
cannot safely be assumed to represent the intended event sequence.

### Handling decision

- Preserve original event dates.
- Do not silently replace or shift event dates.
- Retain event IDs for sequence-level investigation.
- Flag the affected records in downstream analysis.
- Do not rely on event dates for time-based churn, expansion, or
  contraction calculations until a defensible handling method is
  established.

The reason for the date inconsistency is not confirmed.

## 7. Marketing Data Coverage

- Revenue and marketing data cover the same 36 monthly periods.
- Five acquisition channels are present.
- All 180 expected month-channel combinations are present.
- No marketing channels exist outside the customer acquisition
  channel categories.

## 8. Other Observations

- The customer and subscription lifetime_value columns are identical.
  They should be treated as duplicated attributes, not independent
  validation of customer lifetime value.
- Monthly revenue record counts vary across the 36-month period.
  Record counts must not be used as a substitute for revenue growth.
- The source repository README describes approximately 10,707
  subscription events, while the acquired CSV contains 10,706 rows.
- Publisher-reported headline KPIs have not been independently
  reproduced and are not accepted as verified project results.

## 9. Limitations and Next Steps

The initial audit has not yet established:

- Whether monthly revenue MRR values are correctly aggregated for
  every reporting period.
- Whether monthly revenue event types accurately represent monthly
  revenue movements.
- Whether marketing spend can support defensible CAC calculations.
- Whether lifetime value and tenure fields have valid business
  definitions.
- Whether the data supports reliable cohort and retention metrics.

These questions must be investigated before final KPI definitions
and analytical conclusions are approved.

## 10. Extended Distribution and Business-Rule Investigation

### Customer and Subscription Distributions

- Customer counts are reasonably distributed across the six industries.
- The largest employee-size groups are 1–10 and 11–50 employees.
- Paid Search is the largest acquisition channel, followed by LinkedIn Ads.
- Starter is the most common subscription plan (2,979 records).
- Subscription MRR has a strongly right-skewed distribution.
- The 1,626 zero-MRR subscription records correspond exactly to churned subscriptions. These records are retained as valid lifecycle records, not treated as missing or invalid MRR.

### Lifetime Value

- The customer and subscription tables contain identical lifetime_value values for every customer.
- Average lifetime_value is 34,144.78 and median is 4,824.33.
- Customer-level lifetime_value does not equal the sum of recorded monthly MRR for any of the 5,000 customers within a tolerance of 0.01.
- The source's lifetime_value calculation method is unknown.
- Decision: retain the source field for reference, but exclude it from validated LTV and LTV:CAC calculations until its definition is established.

### Tenure

- Average supplied tenure_months is 12.64; median is 11.
- There are 464 records with zero-month tenure: 231 active and 233 churned.
- Compared with calendar-month differences calculated using December 31, 2024 as the reference date for active subscriptions, 2,810 records match exactly, 1,237 differ by -1 month, and 953 differ by +1 month.
- The source's tenure calculation convention is unknown.
- Decision: retain tenure_months as a source-provided field, document the uncertainty, and do not silently recalculate or overwrite it.

### Monthly Revenue Behaviour

- Monthly revenue records cover 36 months from January 2022 to December 2024.
- The sum of monthly MRR records increases from 61,909.67 in January 2022 to 1,468,037.84 in December 2024.
- The number of customer records per month also increases over the period.
- Monthly revenue event_type aggregation shows zero MRR for churn records, positive MRR for contraction records, and expansion records only in 2024.
- The monthly revenue event_type amounts do not reconcile conceptually or numerically with subscription_events delta_mrr.
- Decision: use monthly revenue MRR for monthly snapshot aggregation, subject to semantic confirmation. Do not calculate MRR movements by summing monthly revenue MRR grouped by event_type.

### Subscription Event Movements

- Subscription event delta_mrr equals new_mrr minus old_mrr for all event records.
- Event IDs preserve the MRR transition sequence, but event ID order does not consistently follow event_date order.
- 248 expansion/contraction events occur before the corresponding subscription start date.
- Sorting events by event date produces 383 MRR transition-chain mismatches, while sorting by event ID produces none.
- Expansion and contraction event dates therefore have unresolved chronology limitations.
- Decision: retain original event dates and event IDs. Do not shift dates or silently remove affected records. Time-based movement analysis requires an explicit documented treatment.

### Marketing Spend and Acquisition Feasibility

- Marketing data contains 180 records covering 36 months and five channels.
- Every month/channel combination has a corresponding spend record.
- Customer signup dates and acquisition channels produce 5,000 derived signup records.
- All 180 month/channel combinations have at least one derived signup and a corresponding spend value.
- Channel-level spend divided by derived signups produces exploratory implied CAC values.
- The source does not provide campaign attribution, spend-to-conversion lag, or confirmation that signup month is the correct spend attribution period.
- Decision: retain implied CAC only as an exploratory proxy based on signup attribution. Do not present it as verified CAC.

### Additional Limitations

1. The publisher's README headline metrics have not been independently validated.
2. The lifetime_value definition is unknown.
3. The tenure_months calculation convention is unknown.
4. Monthly revenue event_type labels do not provide verified MRR movement amounts.
5. Subscription event chronology has unresolved date anomalies.
6. Marketing spend attribution to customer signups is not independently established.
7. The dataset is synthetic and should not be presented as evidence of actual SaaS market performance.

### Day 3 Assessment Status

Extended distribution, revenue, tenure, event, and acquisition-feasibility investigations are complete.

The Day 3 investigation was completed before the Day 4 cleaning stage.
Raw data remained unchanged during the investigation. Cleaning and KPI
calculations were still pending at that stage.

## 11. Day 4 — Cleaning and Standardisation

### Cleaning Pipeline

A reproducible cleaning pipeline was implemented in `src/cleaning.py`.

The pipeline reads the five immutable source CSV files from `data/raw/`, applies explicit data type conversions, validates data integrity and business-rule consistency, and exports the processed datasets to `data/processed/`.

### Standardisation Decisions

| Data field | Standardisation |
|---|---|
| Customer and event identifiers | String, except numeric `event_id` |
| Categorical attributes | String |
| Signup, start, end and event dates | Datetime |
| Monthly period (`month`) | Datetime, represented by the first day of the month |
| Year and month number | Integer |
| Churn flag | Integer (0/1) |
| Tenure | Integer |
| MRR, LTV, delta MRR and marketing spend | Float |

The following source attributes were preserved without recalculation:

- `lifetime_value`
- `tenure_months`
- Subscription event dates and event IDs
- Existing MRR values and event classifications

### Missing-Value Treatment

- The 3,374 missing subscription `end_date` values were retained because they correspond to active subscriptions.
- No missing values were artificially imputed.
- No source values were silently replaced or inferred.

### Validation Implemented

The cleaning pipeline validates:

1. Expected source columns and column order.
2. Allowed categorical values for configured fields.
3. Candidate-key uniqueness.
4. Required-field completeness, allowing nullable subscription end dates.
5. Churn status and end-date consistency.
6. Customer foreign-key relationships.
7. Subscription event MRR arithmetic (`delta_mrr = new_mrr - old_mrr`).
8. Monthly year and month-number consistency.
9. Monthly quarter and month-name consistency.

### Export Verification

All five processed datasets were exported successfully.

| Dataset | Exported rows |
|---|---:|
| customers | 5,000 |
| subscriptions | 5,000 |
| monthly_revenue | 68,490 |
| marketing_spend | 180 |
| subscription_events | 10,706 |
| **Total** | **89,376** |

Independent post-export checks confirmed:

- Expected row counts and column order were preserved.
- No duplicate complete rows were found.
- All source-to-output column comparisons passed.
- Numeric values matched within a tolerance of 1e-10.
- Date values were preserved, accounting for the intentional monthly-date conversion.
- Missing active-subscription end dates were preserved.
- Raw CSV SHA-256 checksums remained unchanged.

### Day 4 Assessment Status

The initial cleaning and standardisation pipeline is implemented and successfully executed. All five processed datasets passed the current validation and independent source-to-output comparison checks.

Raw source files remain unchanged. Processed CSVs are generated locally and are not committed to Git.

KPI calculations and analytical modelling have not yet started.

## 12. Overall Audit Status

- Source inventory and provenance documentation: complete.
- Structural and relationship checks: complete.
- Extended distribution and business-rule investigations: complete.
- Cleaning and standardisation pipeline: implemented and validated.
- PostgreSQL database and relational schema: complete.
- Transactional initial data loading: complete.
- Database integrity and source-to-database verification: passed.
- Initial analytical SQL views and KPI calculations: implemented and validated; broader KPI analysis and documentation: in progress.

## 13. Day 5 — PostgreSQL Foundation and Data Loading

### Database Setup

A local PostgreSQL 18.6 database was provisioned for the project.

| Setting | Configuration |
|---|---|
| Database | `saas_analytics` |
| Application role | `saas_analytics_user` |
| Schema | `analytics` |
| Python database interface | SQLAlchemy |
| PostgreSQL driver | psycopg 3 |

A dedicated application role was created without superuser privileges. The `analytics` schema contains five source-aligned relational tables:

- `customers`
- `subscriptions`
- `monthly_revenue`
- `marketing_spend`
- `subscription_events`

Primary keys, foreign keys, check constraints, and supporting indexes were created.

### Secure Python Connection

Database configuration is managed through:

- `src/config.py` — loads and validates environment settings.
- `src/database.py` — creates the SQLAlchemy engine and provides a connection test.
- `.env` — stores local credentials and is excluded from Git.
- `.env.example` — provides a credential-free configuration template.

The connection was tested successfully. Database credentials are not printed or stored in tracked project files.

### Transactional Data Loading

`src/ingest.py` implements the initial loading pipeline.

The loader validates input files and expected columns, parses date fields, preserves blank subscription end dates as SQL `NULL`, and loads the five datasets in foreign-key-safe order.

All datasets are loaded inside a database transaction. Row counts are checked before the transaction commits. The loader refuses to proceed if target tables are already populated, preventing accidental duplicate insertion.

### Loaded Dataset Counts

| Table | Processed CSV rows | PostgreSQL rows |
|---|---:|---:|
| customers | 5,000 | 5,000 |
| subscriptions | 5,000 | 5,000 |
| monthly_revenue | 68,490 | 68,490 |
| marketing_spend | 180 | 180 |
| subscription_events | 10,706 | 10,706 |
| **Total** | **89,376** | **89,376** |

### Database Validation

Independent SQL checks confirmed:

- All five database row counts match the processed CSV files.
- No duplicate primary-key values were found.
- All 3,374 active subscriptions retain `NULL` end dates.
- All 1,626 churned subscriptions have end dates.
- No invalid subscription date combinations were found.
- No subscription event MRR arithmetic mismatches were found.

The sum of all customer-month MRR observations is `26,634,022.22`.

The sum of all monthly channel-level marketing spend observations is `3,294,784.87`.

Both sums cover the complete 36-month dataset. They must not be interpreted as a single month's MRR or as annual revenue.

### Independent Source-to-Database Comparison

`src/verify_database.py` independently compares the cleaned CSV datasets with their corresponding PostgreSQL tables.

All five comparisons passed:

| Dataset | Rows compared | Result |
|---|---:|---|
| customers | 5,000 | PASS |
| subscriptions | 5,000 | PASS |
| monthly_revenue | 68,490 | PASS |
| marketing_spend | 180 | PASS |
| subscription_events | 10,706 | PASS |

Every column and row matched after appropriate normalization of dates, data types, nullable values, and monetary values to two-decimal precision.

This verifies that all 89,376 cleaned records were transferred to PostgreSQL without detected row or column discrepancies.

### Day 5 Assessment Status

- PostgreSQL database and dedicated application role: complete.
- Relational schema creation: complete.
- Secure Python database configuration: complete.
- Transactional initial data loading: complete.
- Database integrity checks: passed.
- Independent source-to-database comparison: passed.
- Analytical SQL views and KPI calculations: pending.

The initial database load is complete. The loading pipeline is designed for an empty target database and is not an incremental refresh process.

## 14. Day 6 — Analytical SQL and Cohort Retention Analysis

### Cohort Definition and Methodology

Customer cohorts are assigned using the calendar month of `customers.signup_date`.

The cohort size is the total number of customers who signed up during that month. Retention is calculated against this original cohort size, including customers who had zero MRR in their signup month.

A customer is considered paying in a given month when their `monthly_revenue.mrr` is greater than zero.

Cohort age is measured in calendar months from the signup month. Retention checkpoints are:

- Month 0 — signup month.
- Month 1 — one calendar month after signup.
- Month 3 — three calendar months after signup.
- Month 6 — six calendar months after signup.
- Month 12 — twelve calendar months after signup.

The retention formula is:

`Retention (%) = Paying customers at checkpoint / Original cohort size * 100`

The analysis uses monthly MRR snapshots. A customer without a monthly revenue record at a checkpoint is treated as not paying at that checkpoint.

### Cohort Coverage and Signup-Month Validation

The dataset contains 36 monthly cohorts from January 2022 through December 2024, covering all 5,000 customers.

All 5,000 customers have a monthly revenue record in their signup month:

- 4,890 customers (97.80%) had positive MRR.
- 110 customers (2.20%) had zero MRR.
- The 110 zero-MRR customers were previously identified as same-day subscription cancellations.

The original signup cohort size is retained as the denominator. Consequently, month-0 retention is not automatically 100%.

### Reactivation Investigation

Monthly customer histories were checked for records where a customer had zero MRR in the previous recorded month and positive MRR in the current month.

| Metric | Result |
|---|---:|
| Reactivation records | 0 |
| Reactivated customers | 0 |

No reactivation was observed in the available monthly revenue history.

This supports interpreting the checkpoint retention figures as customers who remained paying through the respective checkpoint, based on the available monthly records.

### 12-Month Cohort Retention

Only cohorts with a complete 12-month observation window are included in the year-level comparison.

| Metric | 2022 cohorts | 2023 cohorts |
|---|---:|---:|
| Eligible monthly cohorts | 12 | 12 |
| Original customers | 1,491 | 1,775 |
| Paying customers at month 12 | 1,060 | 1,276 |
| Weighted 12-month retention | 71.09% | 71.89% |
| Average monthly cohort retention | 70.16% | 71.37% |

Weighted retention is calculated using the combined paying customers and original customers across all eligible cohorts in each year.

Average cohort retention gives equal weight to each monthly cohort's retention percentage. These two measures are therefore not interchangeable.

The weighted 12-month retention rate increased by 0.80 percentage points between the 2022 and 2023 cohorts. The difference is relatively small and should not be presented as conclusive evidence of improved retention.

Across the 24 eligible monthly cohorts:

- Highest 12-month retention: March 2022, 82.05%.
- Lowest 12-month retention: June 2023, 60.34%.

The 2024 cohorts do not yet have a complete 12-month observation window within the dataset ending in December 2024.

### SQL Implementation

The reusable cohort analysis is implemented in:

- `sql/02_cohort_retention.sql` — creates `analytics.cohort_retention`.
- `sql/03_validate_cohort_retention.sql` — validates retention calculations and business rules.

The view contains:

- Cohort month and original cohort size.
- Cohort age in months.
- Observation month.
- Paying customer count.
- Retention percentage.

Only checkpoints that fall within the observed monthly revenue period are included.

### Cohort View Validation

The view returned the expected 158 cohort-checkpoint records.

| Validation | Result |
|---|---:|
| Total records | 158 |
| Unique cohorts | 36 |
| First cohort | January 2022 |
| Last cohort | December 2024 |
| Checkpoint ages | 5 |
| Incorrect retention calculations | 0 |
| Paying counts exceeding cohort size | 0 |
| Retention percentages outside 0–100% | 0 |

The January, February and March 2022 cohort results were also compared against the original exploratory cohort query. All 15 checkpoint records matched.

### Interpretation and Limitations

- Retention is measured against all original signups, not only customers who initially had positive MRR. This makes the metric a signup-cohort-to-paying retention measure.
- The 110 same-day cancellations remain in the original cohort denominator.
- Retention is based on the synthetic dataset's monthly MRR snapshots and should not be generalized to real-world SaaS businesses.
- No reactivation was observed in the available records.
- The 2024 cohorts have incomplete 12-month observation windows and are excluded from the year-level 12-month comparison.
- The year-level difference is descriptive and does not establish a causal improvement in customer retention.

### Day 6 Cohort Analysis Assessment

- Cohort assignment and denominator definition: established.
- Signup-month coverage: validated.
- Reactivation investigation: completed; none observed.
- Cohort retention calculations: implemented.
- Reusable PostgreSQL cohort view: created.
- View structure and mathematical validation: passed.
- Exploratory results compared with reusable view: passed.
- Cohort methodology and limitations: documented.


### Core SaaS KPI Views

Five reusable PostgreSQL views were created to support recurring revenue and customer analysis.

| SQL View | Purpose |
|---|---|
| `monthly_mrr_movements` | Monthly new, expansion, contraction, churned and net new MRR |
| `annual_mrr_movements` | Annual aggregation of MRR movements |
| `monthly_mrr_trend` | Monthly total MRR, paying customers, average customer MRR and growth |
| `monthly_customer_churn` | Monthly churned customers and customer churn rate |
| `monthly_customer_retention` | Monthly retained customers and customer retention rate |

The views are implemented in:

- `sql/04_create_kpi_views.sql` — creates the five analytical views.
- `sql/05_validate_kpi_views.sql` — validates row counts, reconciliation and calculation consistency.

#### KPI Definitions and Assumptions

- A paying customer has monthly MRR greater than zero.
- MRR movements are classified using consecutive monthly customer observations.
- A customer's first positive MRR observation is classified as new MRR.
- January 2022 opening MRR is included in new MRR because the dataset does not contain an earlier baseline.
- Expansion and contraction represent changes in monthly MRR, not the full MRR snapshot.
- Churn is counted when a previously paying customer has zero MRR in the immediately following month.
- Monthly customer churn rate uses the previous month's paying customer count as its denominator.
- Customer retention is calculated as the complement of monthly customer churn.

#### Core KPI View Validation

All five views were successfully created and verified in the `analytics` schema.

| Validation | Result |
|---|---:|
| Monthly MRR movement records | 36 |
| Annual MRR movement records | 3 |
| Monthly MRR trend records | 36 |
| Monthly customer churn records | 36 |
| Monthly customer retention records | 36 |
| MRR reconciliation mismatches | 0 |
| Annual aggregation mismatches | 0 |
| Incorrect churn rate calculations | 0 |
| Incorrect retention calculations | 0 |
| Churn-retention rate mismatches | 0 |

MRR movement reconciliation was checked for 35 months, excluding January 2022 because no previous-month observation exists. Churn and retention complement checks were also performed for 35 months for the same reason.

#### Interpretation and Limitations

- January 2022 new MRR includes the opening MRR baseline. It should not be interpreted as entirely newly acquired revenue during that month.
- MRR movement classification requires consecutive monthly observations. Gaps in a customer's monthly history are not treated as ordinary month-over-month movements.
- Monthly customer retention is the complement of the defined monthly churn rate, rather than a separate cohort-retention calculation.
- The analysis is based on synthetic monthly revenue snapshots and should not be generalized to real-world SaaS businesses.

### Day 6 Core KPI SQL Assessment

- Monthly MRR movement view: created and validated.
- Annual MRR movement view: created and validated.
- Monthly MRR trend view: created and validated.
- Monthly customer churn view: created and validated.
- Monthly customer retention view: created and validated.
- MRR reconciliation: passed.
- Annual aggregation: passed.
- Churn and retention calculations: passed.
- SQL implementation and validation scripts: saved in the repository.



### Customer Segmentation Analysis

Customer segmentation was performed using industry, employee size and country. The analysis uses the customer and subscription tables, with December 2024 monthly revenue snapshots for current MRR comparisons.

#### Industry Segmentation

| Industry | Total Customers | Active Customers | Churned Customers | Historical Churn Rate |
|---|---:|---:|---:|---:|
| Healthcare | 811 | 520 | 291 | 35.88% |
| Retail | 891 | 593 | 298 | 33.45% |
| SaaS | 784 | 532 | 252 | 32.14% |
| Finance | 875 | 595 | 280 | 32.00% |
| Manufacturing | 796 | 550 | 246 | 30.90% |
| EdTech | 843 | 584 | 259 | 30.72% |

Finance had the highest December 2024 MRR contribution at $274,220.24 (18.68%), while Healthcare contributed $226,121.75 (15.40%). Finance also had the highest average MRR per paying customer at $460.87.

#### Employee-Size Segmentation

| Employee Size | Total Customers | Active Customers | Active Share |
|---|---:|---:|---:|
| 1-10 | 1,781 | 1,188 | 66.70% |
| 11-50 | 1,518 | 1,013 | 66.73% |
| 51-200 | 981 | 659 | 67.18% |
| 201-1000 | 467 | 342 | 73.23% |
| 1000+ | 253 | 172 | 67.98% |

The 201-1000 employee segment had the highest observed active share at 73.23%.

December 2024 MRR was highest among companies with 1-10 employees ($482,637.54; 32.88% of total MRR). The 51-200 employee segment had the highest average MRR per paying customer at $470.11.

#### Country Segmentation

| Country | Total Customers | Active Customers | Churned Customers | Historical Churn Rate |
|---|---:|---:|---:|---:|
| USA | 1,709 | 1,103 | 606 | 35.46% |
| India | 1,037 | 705 | 332 | 32.02% |
| UK | 743 | 519 | 224 | 30.15% |
| Australia | 515 | 342 | 173 | 33.59% |
| Germany | 506 | 354 | 152 | 30.04% |
| Canada | 490 | 351 | 139 | 28.37% |

The USA had the largest customer base and highest historical churn proportion. Canada had the lowest historical churn proportion.

#### Reconciliation and Validation

| Validation | Result |
|---|---:|
| Total subscription records | 5,000 |
| Active subscriptions | 3,374 |
| Churned subscriptions | 1,626 |
| Industry customer count total | 5,000 |
| Employee-size customer count total | 5,000 |
| Country customer count total | 5,000 |
| December 2024 customer revenue records | 3,419 |
| December 2024 paying customers | 3,374 |
| December 2024 zero-MRR customers | 45 |
| December 2024 total MRR | $1,468,037.84 |

The industry, employee-size and country segment counts each reconcile to the 5,000-customer subscription baseline. The December 2024 MRR total agrees with the sum of the industry and employee-size segment MRR results.

#### Interpretation and Limitations

- Historical churn rate is the proportion of customers whose subscription record is marked churned. It is not a monthly churn rate.
- Active share and historical churn proportion describe subscription status in this dataset; they do not establish retention trends or causal relationships.
- MRR segmentation uses the latest available monthly snapshot, December 2024.
- Average MRR is calculated only among customers with positive MRR in that snapshot.
- Differences across industries, employee sizes and countries are descriptive and do not establish that these attributes cause differences in revenue or churn.
- The dataset is synthetic; findings should not be generalized to real-world SaaS businesses.
- Country segmentation was evaluated using customer and subscription status; country-level MRR comparisons were not performed.

### Day 6 Customer Segmentation Assessment

- Industry segmentation: completed.
- Employee-size segmentation: completed.
- Country segmentation: completed.
- Historical churn comparisons: completed.
- December 2024 MRR comparisons: completed for industry and employee size.
- Customer-count reconciliation: passed.
- Latest MRR reconciliation: passed.
