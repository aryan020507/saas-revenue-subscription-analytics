# Data Source and Provenance

## Dataset

**Name:** RevenuePulse – SaaS Revenue Intelligence  
**Publisher:** Md Yusuf (`mdyusufanalytics`)  
**Repository:** https://github.com/mdyusufanalytics/RevenuePulse-SaaS-Revenue-Intelligence  
**Source commit inspected:** `3190a59053c34ea40a31209b2c20582ae7c482da`  
**Source commit date:** 2026-07-27  
**Licence:** MIT (repository LICENSE file inspected)  
**Dataset type:** Synthetic SaaS business data

The publisher describes the dataset as synthetic data designed to
represent SaaS customer, subscription, revenue, marketing, and
subscription-event records.

The repository contains additional SQL, Python, Power BI, and
documentation materials. This project uses only the five CSV files
listed below.

## Acquired Files

| File | Rows | Columns |
|---|---:|---:|
| customers.csv | 5,000 | 9 |
| subscriptions.csv | 5,000 | 10 |
| monthly_revenue.csv | 68,490 | 8 |
| marketing_spend.csv | 180 | 7 |
| subscription_events.csv | 10,706 | 7 |

**Total CSV records:** 89,376

All five CSV files were copied into `data/raw/` without modifying
their contents.

## Data Coverage

- Customer signup dates: 2022-01-01 to 2024-12-27
- Subscription start dates: 2022-01-01 to 2024-12-27
- Subscription event dates: 2022-01-01 to 2024-12-27
- Monthly revenue coverage: January 2022 to December 2024
- Marketing spend coverage: January 2022 to December 2024
- Monthly periods covered: 36

## SHA-256 Checksums

The following checksums identify the acquired raw CSV files:

| File | SHA-256 |
|---|---|
| customers.csv | `6ee788c97d28697b71a346952cfcf052104de42267ff0466f3ad389e258496c1` |
| marketing_spend.csv | `d371c7e449774bb32fd4a3b034ba710b33a591b5cde01a4f57d71cca7cc4f003` |
| monthly_revenue.csv | `c2f624700543c7dbd843dd53925c3a996f5ce6b50a6409c26d6969b6c2fa1643` |
| subscription_events.csv | `17f33086d75682ed130753bd560bc3fc463cea08c8c69f3af05bf812af3c629c` |
| subscriptions.csv | `71010fdefdcfcf2870c8c261839b25f4047adfbb647ec78dc28c3899c94dd8e6` |

## Licence and Attribution Notes

The repository's LICENSE file contains the MIT License.

The repository licence has been inspected. Dataset-specific provenance
and the exact scope of rights over generated data should not be assumed
beyond what the publisher's licence and repository documentation state.

Attribution to the original publisher and preservation of the licence
information are required project practices.

## Data Handling

- Preserve original source files in `data/raw/`.
- Do not modify raw source files.
- Store cleaned and transformed data separately.
- Record cleaning decisions and assumptions.
- Keep raw data out of Git unless its redistribution permissions are
  explicitly established.
- Verify all important metrics independently rather than copying
  headline metrics from the publisher's README.

## Acquisition Status

The five CSV files have been acquired and inspected locally.
Their SHA-256 checksums and byte sizes were compared with the source
repository's Git blobs and matched.

The exact download timestamp was not recorded.
