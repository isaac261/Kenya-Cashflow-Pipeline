import os
from collections import Counter

import psycopg2
from psycopg2.extras import Json, execute_values

from config.db_config import DB_CONFIG


SOURCE_RUN_ID = os.getenv(
    "SOURCE_RUN_ID",
    "0aef72b6f04c48d5be98"
)

TRANSFORM_RUN_ID = os.getenv(
    "TRANSFORM_RUN_ID",
    f"transform-{SOURCE_RUN_ID}"
)

BATCH_SIZE = 5000


def safe_text(value):
    if value is None:
        return ""
    return str(value).strip().lower()


def classify_record(row):
    mode = safe_text(row.get("trx_mode_desc"))
    purpose = safe_text(row.get("trx_prx_purpose"))
    fd_purpose = safe_text(row.get("trx_prx_purpose_fd"))
    direction = safe_text(row.get("trx_direction"))

    try:
        amount = float(row.get("trx_value_kes"))
    except (TypeError, ValueError):
        amount = None

    if (
        "starting balance" in purpose
        or "closing balance" in purpose
        or mode in {"starting balance", "closing balance"}
        or "cash on hand now" in purpose
    ):
        return "balance_snapshot"

    if "in-kind" in mode or purpose in {
        "resources received", "resources given"
    }:
        return "non_cash"

    if any(term in mode for term in [
        "credit", "arrears", "hire purchase", "layaway"
    ]):
        return "financing"

    if any(term in purpose for term in [
        "new borrowing",
        "new borrowinng",
        "new debt",
        "new purchase on credit",
        "new purchases on credit",
        "repayment",
        "arrears paid"
    ]) or "financial liability" in fd_purpose:
        return "financing"

    if any(term in purpose for term in [
        "deposit", "withdrawal", "buying new investments"
    ]) or "financial asset" in fd_purpose:
        return "asset_transfer"

    if any(term in purpose for term in [
        "cash lost", "money lost", "stolen", "missing"
    ]):
        return "cash_adjustment"

    if any(term in mode for term in [
        "gift card", "loyalty card", "points from loyalty"
    ]):
        return "non_cash"

    if not mode or mode in {"automatic", "standing order"}:
        return "review"

    if amount is None or amount <= 0:
        return "review"

    if direction not in {"inflow", "outflow"}:
        return "review"

    return "operating"


def main():
    conn = psycopg2.connect(**DB_CONFIG)

    counts = Counter()
    total = 0
    samples = []

    try:
        with conn.cursor() as write_cur:
            # Register this transformation run.
            write_cur.execute("""
                INSERT INTO pipeline_run_log
                    (run_id, started_at, status, message)
                VALUES (%s, NOW(), 'RUNNING',
                        'Classifying staged raw transactions')
                ON CONFLICT (run_id) DO UPDATE SET
                    started_at = NOW(),
                    finished_at = NULL,
                    status = 'RUNNING',
                    rows_read = NULL,
                    rows_loaded = NULL,
                    rows_rejected = NULL,
                    message = 'Classifying staged raw transactions'
            """, (TRANSFORM_RUN_ID,))

            # Make a rerun safe: remove this run's previous output.
            write_cur.execute("""
                DELETE FROM stg_kfd_classified
                WHERE run_id = %s
            """, (TRANSFORM_RUN_ID,))

        with conn.cursor(name="transformation_read_cursor") as read_cur:
            read_cur.itersize = BATCH_SIZE

            read_cur.execute("""
                SELECT source_row_number, payload
                FROM stg_kfd_transactions
                WHERE run_id = %s
                ORDER BY source_row_number
            """, (SOURCE_RUN_ID,))

            while True:
                batch = read_cur.fetchmany(BATCH_SIZE)

                if not batch:
                    break

                rows_to_save = []

                for source_row, payload in batch:
                    record_type = classify_record(payload)

                    counts[record_type] += 1
                    total += 1

                    rows_to_save.append((
                        TRANSFORM_RUN_ID,
                        source_row,
                        record_type,
                        Json(payload)
                    ))

                    if len(samples) < 10:
                        samples.append((
                            source_row,
                            payload.get("hh_ids"),
                            record_type
                        ))

                with conn.cursor() as write_cur:
                    execute_values(
                        write_cur,
                        """
                        INSERT INTO stg_kfd_classified
                            (run_id, source_row_number, record_type, payload)
                        VALUES %s
                        """,
                        rows_to_save,
                        page_size=BATCH_SIZE
                    )

                print(f"Processed and saved: {total:,} records")

        with conn.cursor() as cur:
            cur.execute("""
                UPDATE pipeline_run_log
                SET finished_at = NOW(),
                    status = 'SUCCESS',
                    rows_read = %s,
                    rows_loaded = %s,
                    rows_rejected = 0,
                    message = 'Classification completed successfully'
                WHERE run_id = %s
            """, (total, total, TRANSFORM_RUN_ID))

        conn.commit()

        print("\n========== CLASSIFICATION SAMPLES ==========")
        for source_row, household, category in samples:
            print(
                f"Row {source_row} | "
                f"Household: {household} | "
                f"Class: {category}"
            )

        print("\n========== CLASSIFICATION SUMMARY ==========")
        print(f"Total records classified: {total:,}")

        for category, count in sorted(counts.items()):
            percentage = count / total * 100 if total else 0
            print(f"{category:20} {count:>10,} ({percentage:6.2f}%)")

        print("\nDatabase writes: Completed")
        print("Original raw records: Preserved")
        print(f"Transformation run ID: {TRANSFORM_RUN_ID}")
        print("RESULT: TRANSFORMATION SUCCESSFUL")

    except Exception:
        conn.rollback()
        print("\nTransformation failed. Database changes were rolled back.")
        raise

    finally:
        conn.close()


if __name__ == "__main__":
    main()
