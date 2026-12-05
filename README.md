# Kenya Household Cashflow Analytics

## Project Overview

Kenya Household Cashflow Analytics is an end-to-end data engineering and analytics project designed to process, transform, validate and analyse household financial transaction data.

The project uses Python for data processing, Apache Airflow for workflow orchestration, PostgreSQL for data storage and Metabase for interactive business intelligence and visualisation.

The objective is to transform raw household transaction records into structured, reliable data that can support analysis of household income, expenditure, cashflow patterns, regional differences and large financial shocks.

## Project Objectives

- Build an automated ETL pipeline for household transaction data.
- Extract and stage raw transaction records.
- Clean, transform and classify financial transactions.
- Implement data quality checks.
- Load processed records into PostgreSQL.
- Orchestrate pipeline execution using Apache Airflow.
- Develop an interactive analytics dashboard using Metabase.
- Generate insights into household cashflow patterns.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | ETL development and data processing |
| Apache Airflow | Pipeline orchestration |
| PostgreSQL | Relational database and data storage |
| Docker | Containerisation and service management |
| Metabase | Business intelligence and visualisation |
| SQL | Data transformation, aggregation and analysis |

## System Architecture

The project follows an ETL architecture:

1. **Extract:** Read raw household transaction records from the source CSV file.
2. **Stage:** Load raw records into PostgreSQL staging tables.
3. **Transform:** Classify and standardise transaction records.
4. **Validate:** Perform data quality checks.
5. **Load:** Store processed transactions in the clean analytical table.
6. **Visualise:** Connect Metabase to PostgreSQL and develop an interactive dashboard.

### Pipeline Workflow

`Raw CSV → Staging → Transformation → Quality Checks → PostgreSQL Clean Table → Metabase Dashboard`

## Apache Airflow Pipeline

The project uses an Airflow DAG named:

`kenya_cashflow_pipeline`

The DAG contains four sequential tasks:

1. `stage_raw` — stages raw transaction data.
2. `transform` — transforms and classifies transactions.
3. `quality_check` — performs data quality validation.
4. `load_clean` — loads processed records into the clean table.

The task dependency is:

`stage_raw → transform → quality_check → load_clean`

## Database Design

The project uses a PostgreSQL database named `kfd`.

The main analytical table is:

`public.household_cashflow_clean`

Important fields include:

| Column | Description |
|---|---|
| transaction_id | Transaction identifier |
| household_id | Household identifier |
| transaction_date | Date of transaction |
| amount | Transaction amount |
| direction | Inflow or outflow |
| signed_amount | Signed transaction amount |
| original_category | Original transaction category |
| standardized_category | Standardised transaction category |
| region_id | Region identifier |
| mode_of_payment | Payment method |
| is_large_shock | Large financial shock indicator |
| quality_flags | Data quality information |
| source_row_number | Original source row reference |
| loaded_at | Record loading timestamp |

Other database tables include:

- `stg_kfd_transactions`
- `stg_kfd_classified`
- `pipeline_run_log`

## Business Intelligence Dashboard

The project includes a Metabase dashboard titled **Kenya Household Cashflow Analytics**.

### Key Performance Indicators

| KPI | Result |
|---|---:|
| Total Inflows | KES 82,934,970 |
| Total Outflows | KES 76,394,712 |
| Net Cashflow | KES 6,540,258 |
| Total Transactions | 369,570 |

Net cashflow is calculated as total inflows less total outflows.

### Analytical Visualisations

The dashboard includes:

1. Monthly Cashflow Trend
2. Cashflow by Category
3. Regional Cashflow Analysis
4. Cashflow by Payment Method
5. Household Cashflow Analysis — Top 15 households
6. Large Financial Shocks Analysis

These visualisations support analysis of income and expenditure patterns, household-level differences, regional activity and exceptional financial transactions.

## Project Structure

```text
kenya-cashflow-pipeline/
│
├── airflow/
│   ├── dags/
│   │   └── kenya_cashflow_pipeline.py
│   └── docker-compose.yaml
│
├── config/
│   └── db_config.py
│
├── data/
│
├── etl/
│   ├── stage_raw.py
│   ├── transform.py
│   ├── quality_check.py
│   └── load_clean.py
│
├── logs/
├── reports/
├── sql/
├── tests/
├── venv/
│
└── README.md
```

## Running the Project

The services are containerised using Docker Compose.

From the project root directory, run:

```powershell
docker compose -f .\airflow\docker-compose.yaml up -d
```

The main interfaces are:

- Apache Airflow: `http://localhost:8082`
- Metabase: `http://localhost:3000`

Database credentials and other environment-specific settings should be configured locally and must not be committed to version control.

## Project Results

The pipeline successfully populated the clean analytical table with **369,570 household transaction records**.

The processed data supports analysis of:

- Household inflows and outflows.
- Net cashflow.
- Monthly financial trends.
- Transaction categories.
- Regional cashflow patterns.
- Payment methods.
- Large financial shocks.

## Limitations and Future Improvements

Potential areas for further development include:

- Expanding data quality and automated testing coverage.
- Improving handling of missing and inconsistent source fields.
- Adding more detailed regional analysis.
- Implementing incremental data loading.
- Adding automated pipeline monitoring and failure notifications.
- Introducing more advanced household cashflow forecasting.

## Conclusion

Kenya Household Cashflow Analytics demonstrates an end-to-end data engineering workflow, integrating data ingestion, transformation, validation, database management, workflow orchestration and business intelligence.

It provides a foundation for converting raw household financial records into structured analytical data and actionable insights.
