# Kenya-Cashflow-Pipeline
An end-to-end data engineering pipeline for Kenyan household transactions, built with Python, Apache Airflow, Docker, and PostgreSQL. Automates ETL, transaction classification, and data-quality checks, loading 369,570 clean records for analysis and Power BI reporting.
# Kenya Cashflow ETL Pipeline

An orchestrated data engineering pipeline that stages, transforms, audits, and loads household cashflow transaction data into PostgreSQL. Apache Airflow coordinates the workflow, Docker Compose runs the services, Python performs the ETL and quality checks, and PostgreSQL stores the staging and cleaned datasets.

## Project status

**Verified end-to-end execution:** December 4, 2026  
**Airflow DAG:** `kenya_cashflow_pipeline`  
**Final table:** `kfd.household_cashflow_clean`  
**Verified final row count:** **369,570**

All four Airflow tasks completed successfully in the verified run. The final database row count was checked independently with PostgreSQL after the DAG completed.

## Architecture

```mermaid
flowchart TD
    A[Source CSV] --> B[stage_raw]
    B --> C[(PostgreSQL: stg_kfd_transactions)]
    C --> D[transform]
    D --> E[(PostgreSQL: stg_kfd_classified)]
    C --> F[quality_check]
    E --> G[load_clean]
    G --> H[(PostgreSQL: household_cashflow_clean)]

    I[Apache Airflow DAG] -. orchestrates .-> B
    I -. orchestrates .-> D
    I -. orchestrates .-> F
    I -. orchestrates .-> G
```

### Technology stack

- **Apache Airflow 3.4.0** — DAG orchestration and task monitoring.
- **Docker Desktop and Docker Compose** — local container environment.
- **CeleryExecutor and Redis** — distributed task execution and message broker.
- **Python** — extraction, transformation, classification, and data-quality auditing.
- **PostgreSQL 16** — Airflow metadata storage and project data storage.
- **SQL** — database schema, staging tables, and final data validation.

The project uses a PostgreSQL database named `airflow` for Airflow metadata and a separate database named `kfd` for the cashflow pipeline data.

## Workflow

The DAG runs four tasks in this order:

1. **`stage_raw`** — reads the source CSV mounted into the worker container at `/opt/airflow/source/diaries_transactions_all.csv` and stages transaction records in `stg_kfd_transactions`. The pipeline also maintains run information in `pipeline_run_log`.
2. **`transform`** — reads the staged records, classifies transaction types, and writes the classified output to `stg_kfd_classified`.
3. **`quality_check`** — scans the staged transaction payloads and reports issues in key fields. This audit is read-only; it does not modify the database.
4. **`load_clean`** — loads eligible operating transaction records into `household_cashflow_clean`.

The dependency chain is:

`stage_raw >> transform >> quality_check >> load_clean`

The DAG is configured for manual triggering (`schedule=None`).

## Database structure

The project schema includes these tables:

| Table | Purpose |
|---|---|
| `pipeline_run_log` | Tracks pipeline execution metadata. |
| `stg_kfd_transactions` | Stores staged source transaction records. |
| `stg_kfd_classified` | Stores transformed and classified records. |
| `household_cashflow_clean` | Stores the cleaned cashflow output. |

The schema is maintained in `sql/schema.sql`.

## Verified execution results

The December 4, 2026 manual DAG run completed with the following task states:

| Airflow task | Result |
|---|---|
| `stage_raw` | Success |
| `transform` | Success |
| `quality_check` | Success |
| `load_clean` | Success |

The quality audit processed **483,949 staged records** and reported the following issue counts:

| Quality finding | Records | Share of audited records |
|---|---:|---:|
| Missing or invalid amount | 519 | 0.11% |
| Missing or invalid direction | 14,912 | 3.08% |
| Missing payment method | 7,657 | 1.58% |
| Zero or negative amount | 4,489 | 0.93% |

These are issue counts by check, not a count of distinct affected transactions; a transaction may be flagged by more than one check. The audit completed successfully while reporting these findings. A successful audit task means the audit ran to completion, not that every source value was error-free.

### Final database verification

After the DAG completed, the final table was checked directly in PostgreSQL:

```sql
SELECT COUNT(*) AS total_clean_records
FROM household_cashflow_clean;
```

Verified result:

```text
 total_clean_records
---------------------
              369570
(1 row)
```

The verified final row count was **369,570**.

## Repository layout

```text
kenya-cashflow-pipeline/
├── airflow/
│   ├── dags/
│   │   └── kenya_cashflow_pipeline.py
│   ├── docker-compose.yaml
│   └── .env                 # local configuration; do not commit secrets
├── config/
│   └── db_config.py
├── etl/
│   ├── stage_raw.py
│   ├── transform.py
│   ├── quality_check.py
│   └── load_clean.py
├── sql/
│   └── schema.sql
├── data/
├── logs/
├── reports/
├── tests/
└── README.md
```

The source CSV is mounted into the containers from the host machine. It is not embedded in this README.

## Local execution

From the project root in PowerShell, start the services with:

```powershell
docker compose -f .\airflow\docker-compose.yaml up -d
```

Open the Airflow interface at [http://localhost:8082](http://localhost:8082), locate `kenya_cashflow_pipeline`, and trigger the DAG manually. Monitor the four tasks in Graph view. After a successful run, verify the final table count using the SQL query above.

## Evidence to include in a portfolio

Capture and retain these items from your own environment:

1. Airflow Graph view showing all four tasks in the successful state.
2. The `quality_check` task log showing the audit summary and `RESULT: QUALITY AUDIT COMPLETE`.
3. The PostgreSQL query and result showing `369570` rows in `household_cashflow_clean`.
4. Optionally, a database schema view showing the four project tables.

These pieces of evidence demonstrate orchestration, execution, data-quality inspection, and persistence of the final output.

## Further improvements

- Define explicit quality thresholds and decide whether selected findings should warn, quarantine, or fail a run.
- Add automated unit and integration tests for the ETL transformations and database loading logic.
- Add reconciliation checks between staged, classified, and loaded record counts.
- Add structured run metrics and failure alerts.
- Document transaction classification rules and data-dictionary definitions for the final table.

## Notes

This README documents the verified local execution described above. It does not claim the pipeline is production-hardened. Before deploying beyond a local environment, review secrets management, access controls, retry behavior, resource limits, data retention, monitoring, and recovery procedures.
