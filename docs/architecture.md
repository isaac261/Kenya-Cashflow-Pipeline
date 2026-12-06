# System Architecture

## 1. Overview

The Kenya Household Cashflow Analytics project implements an end-to-end ETL architecture that converts raw household transaction data into structured analytical data.

The system integrates Python, Apache Airflow, PostgreSQL, Docker and Metabase.

## 2. Architecture Components

### Data Source
The pipeline begins with a CSV file containing household financial transaction records.

### Data Extraction and Staging
The Python extraction script reads the source data in batches and loads raw transaction records into PostgreSQL staging tables.

Primary staging table:
- `stg_kfd_transactions`

### Data Transformation
The transformation process standardises and classifies transaction records.

It processes financial records into categories such as:
- Balance snapshots
- Non-cash transactions
- Financing
- Asset transfers
- Cash adjustments

The classified records are stored in:
- `stg_kfd_classified`

### Data Quality Validation
The quality-check stage evaluates processed records before they are loaded into the final analytical table.

The pipeline also maintains execution information in:
- `pipeline_run_log`

### Data Loading
The loading process transfers validated and transformed records into the final analytical table:

`household_cashflow_clean`

### Data Visualisation
Metabase connects to PostgreSQL and uses the clean analytical table to generate dashboard visualisations and financial KPIs.

## 3. Workflow Orchestration

Apache Airflow manages the execution of the ETL workflow through a DAG named:

`kenya_cashflow_pipeline`

The DAG contains four sequential tasks:

```text
stage_raw
    |
    v
transform
    |
    v
quality_check
    |
    v
load_clean
```

Each task is dependent on the successful completion of the preceding task.

## 4. Infrastructure and Deployment

Docker Compose manages the project's containerised services.

The architecture separates the responsibilities of:
- Workflow orchestration
- Data storage
- Data processing
- Business intelligence

PostgreSQL provides persistent relational data storage, while Metabase provides the analytical interface.

## 5. End-to-End Data Flow

```text
Source CSV
    |
    v
Python Extraction
    |
    v
PostgreSQL Staging
    |
    v
Python Transformation
    |
    v
Classified Transactions
    |
    v
Data Quality Checks
    |
    v
Clean Analytical Table
    |
    v
Metabase Dashboard
```

## 6. Architectural Outcome

The architecture establishes a repeatable workflow for processing household financial transaction data and making it available for downstream analytics.

It demonstrates the integration of ETL development, database management, workflow orchestration, containerisation and business intelligence.
