import os
from collections import Counter
from datetime import datetime

import psycopg2

from config.db_config import DB_CONFIG


RUN_ID = os.getenv(
    "RUN_ID",
    "0aef72b6f04c48d5be98"
)

BATCH_SIZE = 5000


def main():
    conn = psycopg2.connect(**DB_CONFIG)

    counts = Counter()
    total = 0

    try:
        with conn.cursor(name="quality_read_cursor") as cur:
            cur.itersize = BATCH_SIZE

            cur.execute("""
                SELECT payload
                FROM stg_kfd_transactions
                WHERE run_id = %s
                ORDER BY source_row_number
            """, (RUN_ID,))

            while True:
                batch = cur.fetchmany(BATCH_SIZE)
                if not batch:
                    break

                for (row,) in batch:
                    total += 1

                    household = row.get("hh_ids")
                    raw_date = row.get("trx_date")
                    raw_amount = row.get("trx_value_kes")
                    direction = str(
                        row.get("trx_direction") or ""
                    ).strip().lower()
                    mode = str(
                        row.get("trx_mode_desc") or ""
                    ).strip().lower()

                    if not household:
                        counts["missing_household"] += 1

                    try:
                        datetime.strptime(raw_date, "%d%b%Y")
                    except (ValueError, TypeError):
                        counts["invalid_or_missing_date"] += 1

                    try:
                        amount = float(raw_amount)
                        if amount <= 0:
                            counts["zero_or_negative_amount"] += 1
                    except (ValueError, TypeError):
                        counts["missing_or_invalid_amount"] += 1

                    if direction not in {"inflow", "outflow"}:
                        counts["missing_or_invalid_direction"] += 1

                    if not mode:
                        counts["missing_payment_method"] += 1

                print(f"Audited: {total:,} records")

        print("\n========== DATA QUALITY SUMMARY ==========")
        print(f"Total records: {total:,}")

        for issue, count in sorted(counts.items()):
            percentage = count / total * 100
            print(f"{issue:35} {count:>10,} ({percentage:6.2f}%)")

        print("\nDatabase writes: 0")
        print("RESULT: QUALITY AUDIT COMPLETE")

    finally:
        conn.rollback()
        conn.close()


if __name__ == "__main__":
    main()
