import os
from datetime import datetime
from decimal import Decimal, InvalidOperation

import psycopg2
from psycopg2.extras import execute_values

from config.db_config import DB_CONFIG


SOURCE_RUN = os.getenv(
    "SOURCE_RUN",
    "transform-0aef72b6f04c48d5be98"
)

LOAD_RUN = os.getenv(
    "LOAD_RUN",
    "load-0aef72b6f04c48d5be98"
)

BATCH_SIZE = 5000

REGION_MAP = {
    "KNBO": 1,
    "KMOM": 2,
    "KMAK": 3,
    "KVIH": 4,
    "KELD": 5,
}

def clean_text(value):
    if value is None:
        return ""
    return str(value).strip()

def convert_record(source_row_number, payload):
    household_id = clean_text(payload.get("hh_ids"))
    date_text = clean_text(payload.get("trx_date"))
    direction = clean_text(payload.get("trx_direction")).lower()

    amount = Decimal(str(payload.get("trx_value_kes")))
    transaction_date = datetime.strptime(
        date_text, "%d%b%Y"
    ).date()

    if not household_id:
        raise ValueError(f"Missing household ID at row {source_row_number}")

    if amount <= 0:
        raise ValueError(f"Invalid amount at row {source_row_number}")

    if direction not in ("inflow", "outflow"):
        raise ValueError(f"Invalid direction at row {source_row_number}")

    signed_amount = amount if direction == "inflow" else -amount

    mode = clean_text(payload.get("trx_mode_desc"))

    if mode == "Cash":
        payment_method = "cash"
    elif mode.startswith("Mobile money transfer"):
        payment_method = "mpesa"
    elif mode == "Transfer into bank, SACCO, or MFI account":
        payment_method = "bank"
    else:
        payment_method = "other"

    prefix = household_id[:4]
    region_id = REGION_MAP.get(prefix)

    purpose = clean_text(payload.get("trx_prx_purpose"))
    original_category = clean_text(payload.get("trx_type_desc"))

    standardised_category = purpose or original_category

    if not standardised_category:
        raise ValueError(f"Missing category at row {source_row_number}")

    quality_flags = (
        "region_unresolved" if region_id is None else None
    )

    transaction_id = f"KFD-{source_row_number:010d}"

    return (
        transaction_id,
        household_id,
        transaction_date,
        amount,
        direction,
        signed_amount,
        original_category or None,
        standardised_category,
        region_id,
        payment_method,
        False,
        quality_flags,
        source_row_number,
    )

def main():
    print("Connecting to PostgreSQL...")

    read_conn = psycopg2.connect(**DB_CONFIG)
    write_conn = psycopg2.connect(**DB_CONFIG)

    try:
        read_cursor = read_conn.cursor(name="clean_source_reader")

        read_cursor.itersize = BATCH_SIZE

        write_cursor = write_conn.cursor()

        write_cursor.execute(
            """
            INSERT INTO pipeline_run_log
                (run_id, started_at, status, rows_read,
                 rows_loaded, rows_rejected, message)
            VALUES (%s, NOW(), 'RUNNING', 0, 0, 0, %s)
            ON CONFLICT (run_id) DO UPDATE SET
                started_at = NOW(),
                finished_at = NULL,
                status = 'RUNNING',
                rows_read = 0,
                rows_loaded = 0,
                rows_rejected = 0,
                message = EXCLUDED.message
            """,
            (LOAD_RUN, "Loading operating transactions into clean table")
        )

        read_cursor.execute(
            """
            SELECT source_row_number, payload
            FROM stg_kfd_classified
            WHERE run_id = %s
              AND record_type = 'operating'
            ORDER BY source_row_number
            """,
            (SOURCE_RUN,)
        )

        insert_sql = """
            INSERT INTO household_cashflow_clean (
                transaction_id, household_id, transaction_date,
                amount, direction, signed_amount,
                original_category, standardised_category,
                region_id, mode_of_payment, is_large_shock,
                quality_flags, source_row_number
            )
            VALUES %s
            ON CONFLICT (transaction_id) DO UPDATE SET
                household_id = EXCLUDED.household_id,
                transaction_date = EXCLUDED.transaction_date,
                amount = EXCLUDED.amount,
                direction = EXCLUDED.direction,
                signed_amount = EXCLUDED.signed_amount,
                original_category = EXCLUDED.original_category,
                standardised_category = EXCLUDED.standardised_category,
                region_id = EXCLUDED.region_id,
                mode_of_payment = EXCLUDED.mode_of_payment,
                is_large_shock = EXCLUDED.is_large_shock,
                quality_flags = EXCLUDED.quality_flags,
                source_row_number = EXCLUDED.source_row_number,
                loaded_at = NOW()
        """

        total = 0

        while True:
            rows = read_cursor.fetchmany(BATCH_SIZE)

            if not rows:
                break

            clean_rows = [
                convert_record(source_row_number, payload)
                for source_row_number, payload in rows
            ]

            execute_values(
                write_cursor,
                insert_sql,
                clean_rows,
                page_size=BATCH_SIZE
            )

            total += len(clean_rows)

            write_cursor.execute(
                """
                UPDATE pipeline_run_log
                SET rows_read = %s, rows_loaded = %s
                WHERE run_id = %s
                """,
                (total, total, LOAD_RUN)
            )

            print(f"Loaded batch: {total:,} records")

        if total != 369570:
            raise ValueError(
                f"Expected 369,570 records but processed {total:,}"
            )

        write_cursor.execute(
            """
            UPDATE pipeline_run_log
            SET finished_at = NOW(),
                status = 'SUCCESS',
                rows_read = %s,
                rows_loaded = %s,
                rows_rejected = 0,
                message = 'Operating transactions loaded successfully'
            WHERE run_id = %s
            """,
            (total, total, LOAD_RUN)
        )

        write_conn.commit()

        print("\n========== LOADING SUMMARY ==========")
        print(f"Records loaded: {total:,}")
        print(f"Load run ID: {LOAD_RUN}")
        print("Original staging data: Preserved")
        print("RESULT: SUCCESS")

    except Exception as error:
        if write_conn:
            write_conn.rollback()

        print("\nLOADING FAILED")
        print(f"Reason: {error}")
        print("The clean-table loading transaction was rolled back.")
        raise

    finally:
        if read_conn:
            read_conn.close()
        if write_conn:
            write_conn.close()

if __name__ == "__main__":
    main()

