from datetime import datetime
from airflow.sdk import DAG
from airflow.providers.standard.operators.bash import BashOperator

ETL = "/opt/airflow/project/etl"
PROJECT = "/opt/airflow/project"

with DAG(
    dag_id="kenya_cashflow_pipeline",
    start_date=datetime(2026, 11, 1),
    schedule=None,
    catchup=False,
    tags=["kenya-cashflow"],
) as dag:

    stage = BashOperator(
        task_id="stage_raw",
        bash_command=f"PYTHONPATH={PROJECT} python {ETL}/stage_raw.py",
        env={"RUN_ID": "{{ run_id }}"},
        append_env=True,
    )

    transform = BashOperator(
        task_id="transform",
        bash_command=f"PYTHONPATH={PROJECT} python {ETL}/transform.py",
        env={
            "SOURCE_RUN_ID": "{{ run_id }}",
            "TRANSFORM_RUN_ID": "transform-{{ run_id }}",
        },
        append_env=True,
    )

    check = BashOperator(
        task_id="quality_check",
        bash_command=f"PYTHONPATH={PROJECT} python {ETL}/quality_check.py",
        env={"RUN_ID": "{{ run_id }}"},
        append_env=True,
    )

    load = BashOperator(
        task_id="load_clean",
        bash_command=f"PYTHONPATH={PROJECT} python {ETL}/load_clean.py",
        env={
            "SOURCE_RUN": "transform-{{ run_id }}",
            "LOAD_RUN": "load-{{ run_id }}",
        },
        append_env=True,
    )

    stage >> transform >> check >> load
