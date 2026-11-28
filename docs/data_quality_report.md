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

## 10. Audit Status

Initial file inventory, structural checks, relationship checks,
date-bound checks, and selected cross-table consistency checks
are complete.

Cleaning and KPI calculations have not yet started.
