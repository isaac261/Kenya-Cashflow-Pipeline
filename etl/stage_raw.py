from pathlib import Path
import uuid
import json
import os

import pandas as pd
import psycopg2
from psycopg2.extras import execute_values, Json

from config.db_config import DB_CONFIG

SOURCE = Path(
    os.getenv(
        "SOURCE_CSV",
        "/opt/airflow/source/diaries_transactions_all.csv"
    )
)

BATCH_SIZE = 10000

def main():
    if not SOURCE.exists():
        raise FileNotFoundError(f"Source file not found: {SOURCE}")

    conn = psycopg2.connect(**DB_CONFIG)

    run_id = os.getenv("RUN_ID") or uuid.uuid4().hex[:20]
    total_rows = 0

    try:
        with conn.cursor() as cur:
            cur.execute("""
                INSERT INTO pipeline_run_log
                    (run_id, started_at, status, rows_read, rows_loaded, rows_rejected)
                VALUES (%s, NOW(), 'RUNNING', 0, 0, 0)
            """, (run_id,))
        conn.commit()

        print(f"Pipeline run started: {run_id}")
        print("Reading and staging source records...")

        for batch_number, chunk in enumerate(
            pd.read_csv(SOURCE, chunksize=BATCH_SIZE),
            start=1
        ):
            payloads = json.loads(
                chunk.to_json(orient="records", date_format="iso")
            )

            first_row = total_rows + 1

            records = [
                (run_id, first_row + i, "raw", Json(payload))
                for i, payload in enumerate(payloads)
            ]

            with conn.cursor() as cur:
                execute_values(
                    cur,
                    """
                    INSERT INTO stg_kfd_transactions
                        (run_id, source_row_number, record_type, payload)
                    VALUES %s
                    """,
                    records,
                    page_size=1000
                )

                total_rows += len(chunk)

                cur.execute("""
                    UPDATE pipeline_run_log
                    SET rows_read = %s, rows_loaded = %s
                    WHERE run_id = %s
                """, (total_rows, total_rows, run_id))

            conn.commit()

            print(
                f"Batch {batch_number}: "
                f"{len(chunk):,} records | "
                f"Staged: {total_rows:,}"
            )

        with conn.cursor() as cur:
            cur.execute("""
                UPDATE pipeline_run_log
                SET finished_at = NOW(),
                    status = 'SUCCESS',
                    message = 'Raw source records staged as JSONB.'
                WHERE run_id = %s
            """, (run_id,))

        conn.commit()

        print("\n========== STAGING SUMMARY ==========")
        print(f"Run ID: {run_id}")
        print(f"Records staged: {total_rows:,}")
        print("Record type: raw")
        print("RESULT: SUCCESS")

    except Exception as error:
        conn.rollback()

        with conn.cursor() as cur:
            cur.execute("""
                UPDATE pipeline_run_log
                SET finished_at = NOW(),
                    status = 'FAILED',
                    message = %s
                WHERE run_id = %s
            """, (str(error)[:1000], run_id))

        conn.commit()
        raise

    finally:
        conn.close()

if __name__ == "__main__":
    main()
