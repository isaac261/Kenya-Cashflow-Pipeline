## 7. Architecture Diagram

The following diagram illustrates the movement of data through the pipeline, from the raw source file to the final analytical dashboard.

```mermaid
flowchart TD
    A["Raw Household Transactions CSV"] --> B["Python: stage_raw.py"]
    B --> C[("PostgreSQL: stg_kfd_transactions")]
    C --> D["Python: transform.py"]
    D --> E[("PostgreSQL: stg_kfd_classified")]
    E --> F["Python: quality_check.py"]
    F --> G["Python: load_clean.py"]
    G --> H[("PostgreSQL: household_cashflow_clean")]
    H --> I["Metabase Analytics Dashboard"]

    J["Apache Airflow DAG"] -.-> B
    J -.-> D
    J -.-> F
    J -.-> G

    B -.-> K[("pipeline_run_log")]
    G -.-> K
```

Docker Compose manages the containerised services supporting the workflow.
