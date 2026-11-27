# SaaS Revenue & Subscription Analytics

An end-to-end data analytics project focused on understanding SaaS recurring revenue, subscription lifecycle, customer churn, retention, and growth efficiency.

## Business Problem

SaaS businesses depend on recurring subscriptions. Understanding monthly recurring revenue (MRR), subscription movements, customer churn, and retention helps stakeholders evaluate revenue performance and identify areas that may require attention.

This project aims to build a reproducible analytics workflow that transforms subscription-related source data into validated metrics, SQL analysis, and business-facing visualisations.

## Project Objectives

- Inspect and document the source datasets, their structure, and data quality.
- Build a reproducible data cleaning and validation workflow.
- Store validated data in PostgreSQL.
- Calculate and validate recurring revenue and subscription metrics.
- Analyse subscription lifecycle, churn, and customer retention.
- Evaluate acquisition efficiency and customer lifetime value only where the available data supports defensible calculations.
- Build an interactive Power BI dashboard.
- Communicate findings, assumptions, and limitations clearly.

## Project Scope

The project covers data ingestion, profiling, cleaning, database modelling, SQL analysis, Python-based analytics, KPI validation, and dashboard development.

This is an analytics and decision-support project. It is not a subscription billing platform or a production payment-processing system.

## Planned Deliverables

- Reproducible Python data pipeline
- PostgreSQL database schema and analytical queries
- Data quality and validation reports
- Documented KPI definitions and assumptions
- Power BI dashboard
- Final analytical report
- Project documentation and presentation

## Technology Stack

- Python
- Pandas and NumPy
- PostgreSQL
- SQLAlchemy and psycopg
- JupyterLab
- Matplotlib and Seaborn
- Power BI
- Git and GitHub
- pytest

The exact dependency versions will be selected after compatibility checks.

## Repository Structure

```text
data/          Source, intermediate, and processed data
notebooks/     Exploratory analysis and investigations
src/           Reusable Python modules
sql/           Database schema and analytical SQL
tests/         Automated validation and metric tests
dashboard/     Power BI project and exports
reports/       Figures and final analytical report
docs/          Data provenance, definitions, and project documentation
```

## Data Source

The dataset will be documented after acquisition and inspection. Its source, licence, retrieval date, schema, and limitations will be recorded before analysis begins.

Any synthetic-data characteristics will be disclosed in the final project.

## Project Status

**Current phase:** Repository foundation and environment setup.

The dataset, database, analytical pipeline, and dashboard have not yet been implemented.

## Reproducibility

Setup instructions, dependency versions, data preparation steps, database configuration, and execution order will be documented as the project develops.

## Limitations

Metrics and conclusions will depend on the fields and quality of the source data. Unsupported calculations and causal claims will be excluded or clearly identified as limitations.
