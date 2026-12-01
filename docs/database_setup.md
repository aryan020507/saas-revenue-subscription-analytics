# PostgreSQL Database Setup and Data Loading

## 1. Overview

The project uses PostgreSQL as its relational analytical database.

| Setting | Value |
|---|---|
| Database | `saas_analytics` |
| Database role | `saas_analytics_user` |
| Schema | `analytics` |
| PostgreSQL version used during setup | 18.6 |
| Python database interface | SQLAlchemy |
| PostgreSQL driver | psycopg 3 |

The application role is a dedicated login role without superuser
privileges.

## 2. Database Schema

The schema definition is maintained in `sql/01_create_schema.sql`.

It creates five source-aligned tables:

| Table | Primary key | Purpose |
|---|---|---|
| `analytics.customers` | `customer_id` | Customer and acquisition attributes |
| `analytics.subscriptions` | `customer_id` | Subscription status and plan attributes |
| `analytics.monthly_revenue` | (`customer_id`, `month`) | Monthly customer-level MRR observations |
| `analytics.marketing_spend` | (`month`, `channel`) | Monthly marketing spend by channel |
| `analytics.subscription_events` | `event_id` | Subscription lifecycle event records |

The schema includes primary keys, foreign keys, check constraints, and
indexes.

## 3. Local Environment Configuration

Install project dependencies:

```bash
python -m pip install -r requirements.txt
```

Create a local `.env` file using `.env.example` as a template. Set
the database connection values and your local PostgreSQL password.
Never commit `.env`; it is ignored by Git.

## 4. Python Database Connection

`src/config.py` loads and validates database settings.

`src/database.py` creates the SQLAlchemy engine using the
`postgresql+psycopg` driver and `pool_pre_ping=True`.

Test the connection:

```bash
python -m src.database
```

The connection test reports the database, user, and schema without
printing the password.


## 5. Create the Database Schema

The SQL script `sql/01_create_schema.sql` performs the initial
database schema setup. It:

- Creates the `analytics` schema if it does not already exist.
- Creates the five source-aligned tables.
- Creates the required indexes.

For initial setup only, execute:

```bash
psql -h localhost -U saas_analytics_user -d saas_analytics -W \
    -v ON_ERROR_STOP=1 -f sql/01_create_schema.sql
```

**Important:** The script is not fully idempotent. Although schema
creation uses `IF NOT EXISTS`, the table and index creation statements
are not designed to be rerun. Execute it only when the tables do not
already exist. Do not rerun it against the current populated database.


## 6. Cleaned Data Loading

The loader is implemented in `src/ingest.py`.

It reads the five processed CSV files from `data/processed/` in
foreign-key-safe order:

1. customers
2. subscriptions
3. monthly_revenue
4. marketing_spend
5. subscription_events

The loader checks files and columns, converts date fields, preserves
blank subscription end dates as SQL `NULL`, and loads all five
datasets in one transaction.

It refuses to load if any target table is already populated. It is
designed for an initial load, not incremental updates or refreshes.

The following commands are documented for a newly created empty
database only:

```bash
python -m src.ingest --dry-run
python -m src.ingest
```

Do not run these commands against the already populated project
database.

## 7. Source-to-Database Verification

The independent verification script is `src/verify_database.py`.

Run:

```bash
python -m src.verify_database
```

It compares every row and column in each PostgreSQL table with its
corresponding cleaned CSV file. Dates, nullable values, and monetary
values are normalized for comparison. Monetary values are compared
at two-decimal precision.

## 8. Verified Initial Load

The initial load completed successfully.

| Table | CSV rows | PostgreSQL rows |
|---|---:|---:|
| customers | 5,000 | 5,000 |
| subscriptions | 5,000 | 5,000 |
| monthly_revenue | 68,490 | 68,490 |
| marketing_spend | 180 | 180 |
| subscription_events | 10,706 | 10,706 |
| **Total** | **89,376** | **89,376** |

Independent checks confirmed:

- All five table row counts match.
- No duplicate primary-key values were found.
- Subscription churn/end-date combinations satisfy source rules.
- No subscription event MRR arithmetic mismatches were found.
- All five tables match their cleaned CSV sources across every row
  and column.

The sum of all customer-month MRR observations is `26,634,022.22`.
The sum of all monthly channel-level marketing spend observations is
`3,294,784.87`.

These are dataset-wide sums across 36 months, not single-month MRR
or annual revenue.

## 9. Reproducibility Notes

Raw CSV files are preserved separately and are not committed to Git.
Processed CSV files are generated locally by the cleaning pipeline
and are also not committed.

A reproducible local setup requires:

1. Obtaining the source CSV files according to `docs/data_source.md`.
2. Placing them in `data/raw/`.
3. Running the cleaning pipeline to generate `data/processed/`.
4. Provisioning PostgreSQL and configuring `.env`.
5. Creating the schema and loading the processed files.

The database currently contains the initial source-aligned datasets.
Analytical KPI views and business metric calculations are separate
subsequent project stages.
