# Database Data Dictionary

## 1. Overview

The Kenya Household Cashflow Analytics project uses PostgreSQL as its primary relational database.

The database is named `kfd` and contains four main tables supporting transaction staging, classification, pipeline monitoring and analytical reporting.

| Table | Purpose |
|---|---|
| `stg_kfd_transactions` | Stores raw staged transaction records |
| `stg_kfd_classified` | Stores classified transaction records |
| `household_cashflow_clean` | Stores processed analytical transaction records |
| `pipeline_run_log` | Tracks ETL execution information |

---

## 2. Raw Transaction Staging Table

### Table: `stg_kfd_transactions`

This table stores transaction records extracted from the source CSV file before transformation.

| Column | Data Type | Nullable | Description |
|---|---|---|---|
| `run_id` | text | No | Identifies the pipeline execution |
| `source_row_number` | bigint | No | Original row number from the source file |
| `record_type` | text | No | Identifies the type of source record |
| `payload` | jsonb | No | Stores the raw transaction record as JSON |

**Primary Key:** `(run_id, source_row_number)`

**Indexes:**
- Primary key index on `(run_id, source_row_number)`
- `idx_stg_transactions_run` on `(run_id)`

---

## 3. Classified Transaction Staging Table

### Table: `stg_kfd_classified`

This table stores transaction records after the transformation and classification stage.

| Column | Data Type | Nullable | Description |
|---|---|---|---|
| `run_id` | text | No | Identifies the pipeline execution |
| `source_row_number` | bigint | No | Original source row reference |
| `record_type` | text | No | Classification or record type |
| `payload` | jsonb | No | Stores the classified transaction data as JSON |

**Primary Key:** `(run_id, source_row_number)`

**Indexes:**
- Primary key index on `(run_id, source_row_number)`
- `idx_stg_classified_run_type` on `(run_id, record_type)`

---

## 4. Clean Analytical Transaction Table

### Table: `household_cashflow_clean`

This is the primary analytical table used by Metabase for household cashflow reporting and visualisation.

It contains standardised transaction records ready for analytical queries.

| Column | Data Type | Nullable | Description |
|---|---|---|---|
| `transaction_id` | text | No | Unique transaction identifier |
| `household_id` | text | No | Identifies the household |
| `transaction_date` | date | No | Date of the transaction |
| `amount` | numeric | No | Transaction amount |
| `direction` | text | No | Transaction direction, such as inflow or outflow |
| `signed_amount` | numeric | No | Transaction amount represented as a signed value |
| `original_category` | text | Yes | Original transaction category |
| `standardised_category` | text | No | Standardised transaction category |
| `region_id` | integer | Yes | Identifier for the household's region |
| `mode_of_payment` | text | No | Payment method |
| `is_large_shock` | boolean | No | Indicates whether the transaction is classified as a large financial shock |
| `quality_flags` | text | Yes | Stores data quality flags or related information |
| `source_row_number` | bigint | No | Original source row reference |
| `loaded_at` | timestamp with time zone | No | Timestamp when the record was loaded; defaults to the current timestamp |

**Primary Key:** `transaction_id`

**Indexes:**
- Primary key index on `transaction_id`
- `idx_clean_household_date` on `(household_id, transaction_date)`

### Analytical Use

The clean table supports:

- Total household inflows and outflows.
- Net cashflow calculations.
- Monthly cashflow trends.
- Transaction category analysis.
- Regional comparisons.
- Payment method analysis.
- Household-level cashflow analysis.
- Large financial shock analysis.

---

## 5. Pipeline Execution Log

### Table: `pipeline_run_log`

This table maintains execution metadata for ETL pipeline runs.

It supports pipeline monitoring and tracking of processed, loaded and rejected records.

| Column | Data Type | Nullable | Default | Description |
|---|---|---|---|---|
| `run_id` | text | No | — | Unique pipeline execution identifier |
| `started_at` | timestamp with time zone | Yes | — | Pipeline execution start time |
| `finished_at` | timestamp with time zone | Yes | — | Pipeline execution completion time |
| `status` | text | No | — | Execution status |
| `rows_read` | bigint | Yes | 0 | Number of records read |
| `rows_loaded` | bigint | Yes | 0 | Number of records successfully loaded |
| `rows_rejected` | bigint | Yes | 0 | Number of records rejected |
| `message` | text | Yes | — | Execution messages or error information |

**Primary Key:** `run_id`

---

## 6. Database Design Summary

The database follows a staged ETL design.

1. Raw records are stored in `stg_kfd_transactions`.
2. Transformed and classified records are stored in `stg_kfd_classified`.
3. Processed analytical records are loaded into `household_cashflow_clean`.
4. Execution metadata is maintained in `pipeline_run_log`.

The staging tables use JSONB payloads to accommodate source and transformed transaction structures, while the clean analytical table uses structured relational columns for querying and reporting.

## 7. Data Storage and Integrity

The database uses primary keys to enforce record uniqueness and indexes to support common access patterns.

Notable indexing decisions include:

- Transaction-level uniqueness in the clean analytical table.
- Run-based access to raw staging records.
- Run and record-type access to classified records.
- Household and transaction-date access in the clean analytical table.

These structures support the ETL workflow and downstream analytical queries.

## 8. Conclusion

The PostgreSQL database provides the storage foundation for the Kenya Household Cashflow Analytics project.

Its design separates raw staging, classified data, clean analytical records and pipeline execution metadata, making the ETL process easier to organise, monitor and analyse.
