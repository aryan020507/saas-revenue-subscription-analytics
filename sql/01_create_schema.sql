-- ============================================================
-- SaaS Revenue & Subscription Analytics
-- File: 01_create_schema.sql
-- Purpose: Create the five source-aligned analytical tables
-- Schema: analytics
-- ============================================================

BEGIN;

CREATE SCHEMA IF NOT EXISTS analytics;

-- ------------------------------------------------------------
-- 1. CUSTOMERS
-- One row per customer.
-- ------------------------------------------------------------

CREATE TABLE analytics.customers (
    customer_id          TEXT PRIMARY KEY,
    company_name         TEXT NOT NULL,
    industry             TEXT NOT NULL,
    employee_size        TEXT NOT NULL,
    signup_date          DATE NOT NULL,
    sales_rep            TEXT NOT NULL,
    acquisition_channel  TEXT NOT NULL,
    country              TEXT NOT NULL,
    lifetime_value       NUMERIC(14,2) NOT NULL
                         CHECK (lifetime_value >= 0)
);

-- ------------------------------------------------------------
-- 2. SUBSCRIPTIONS
-- One subscription record per customer in this dataset.
-- ------------------------------------------------------------

CREATE TABLE analytics.subscriptions (
    customer_id          TEXT PRIMARY KEY,
    plan_type            TEXT NOT NULL,
    mrr                  NUMERIC(14,2) NOT NULL
                         CHECK (mrr >= 0),
    start_date           DATE NOT NULL,
    end_date             DATE,
    churned              SMALLINT NOT NULL
                         CHECK (churned IN (0, 1)),
    country              TEXT NOT NULL,
    acquisition_channel  TEXT NOT NULL,
    lifetime_value       NUMERIC(14,2) NOT NULL
                         CHECK (lifetime_value >= 0),
    tenure_months        INTEGER NOT NULL
                         CHECK (tenure_months >= 0),

    CONSTRAINT fk_subscriptions_customer
        FOREIGN KEY (customer_id)
        REFERENCES analytics.customers (customer_id),

    CONSTRAINT chk_subscription_churn_dates
        CHECK (
            (churned = 0 AND end_date IS NULL)
            OR
            (churned = 1 AND end_date IS NOT NULL)
        ),

    CONSTRAINT chk_subscription_dates
        CHECK (end_date IS NULL OR end_date >= start_date)
);

-- ------------------------------------------------------------
-- 3. MONTHLY REVENUE
-- One row per customer per month.
-- ------------------------------------------------------------

CREATE TABLE analytics.monthly_revenue (
    customer_id   TEXT NOT NULL,
    month         DATE NOT NULL,
    year          INTEGER NOT NULL,
    quarter       TEXT NOT NULL,
    month_number  INTEGER NOT NULL
                  CHECK (month_number BETWEEN 1 AND 12),
    month_name    TEXT NOT NULL,
    mrr           NUMERIC(14,2) NOT NULL
                  CHECK (mrr >= 0),
    event_type    TEXT NOT NULL,

    CONSTRAINT pk_monthly_revenue
        PRIMARY KEY (customer_id, month),

    CONSTRAINT fk_monthly_revenue_customer
        FOREIGN KEY (customer_id)
        REFERENCES analytics.customers (customer_id),

    CONSTRAINT chk_monthly_revenue_month_start
        CHECK (EXTRACT(DAY FROM month) = 1),

    CONSTRAINT chk_monthly_revenue_calendar
        CHECK (
            year = EXTRACT(YEAR FROM month)::INTEGER
            AND month_number = EXTRACT(MONTH FROM month)::INTEGER
            AND quarter = 'Q' || EXTRACT(QUARTER FROM month)::INTEGER
        )
);

-- ------------------------------------------------------------
-- 4. MARKETING SPEND
-- One row per month per acquisition channel.
-- ------------------------------------------------------------

CREATE TABLE analytics.marketing_spend (
    month         DATE NOT NULL,
    year          INTEGER NOT NULL,
    quarter       TEXT NOT NULL,
    month_number  INTEGER NOT NULL
                  CHECK (month_number BETWEEN 1 AND 12),
    month_name    TEXT NOT NULL,
    channel       TEXT NOT NULL,
    spend         NUMERIC(14,2) NOT NULL
                  CHECK (spend >= 0),

    CONSTRAINT pk_marketing_spend
        PRIMARY KEY (month, channel),

    CONSTRAINT chk_marketing_spend_month_start
        CHECK (EXTRACT(DAY FROM month) = 1),

    CONSTRAINT chk_marketing_spend_calendar
        CHECK (
            year = EXTRACT(YEAR FROM month)::INTEGER
            AND month_number = EXTRACT(MONTH FROM month)::INTEGER
            AND quarter = 'Q' || EXTRACT(QUARTER FROM month)::INTEGER
        )
);

-- ------------------------------------------------------------
-- 5. SUBSCRIPTION EVENTS
-- One row per event.
-- ------------------------------------------------------------

CREATE TABLE analytics.subscription_events (
    event_id     INTEGER PRIMARY KEY,
    customer_id  TEXT NOT NULL,
    event_date   DATE NOT NULL,
    event_type   TEXT NOT NULL,
    old_mrr      NUMERIC(14,2) NOT NULL
                 CHECK (old_mrr >= 0),
    new_mrr      NUMERIC(14,2) NOT NULL
                 CHECK (new_mrr >= 0),
    delta_mrr    NUMERIC(14,2) NOT NULL,

    CONSTRAINT fk_subscription_events_customer
        FOREIGN KEY (customer_id)
        REFERENCES analytics.customers (customer_id),

    CONSTRAINT chk_subscription_event_delta
        CHECK (delta_mrr = new_mrr - old_mrr)
);

-- ------------------------------------------------------------
-- Supporting indexes for common customer and date queries.
-- Primary keys already create their own indexes.
-- ------------------------------------------------------------

CREATE INDEX idx_subscription_events_customer
    ON analytics.subscription_events (customer_id);

CREATE INDEX idx_subscription_events_date
    ON analytics.subscription_events (event_date);

CREATE INDEX idx_monthly_revenue_month
    ON analytics.monthly_revenue (month);

COMMIT;
