CREATE TABLE IF NOT EXISTS pipeline_run_log (
    run_id TEXT PRIMARY KEY,
    started_at TIMESTAMPTZ,
    finished_at TIMESTAMPTZ,
    status TEXT NOT NULL,
    rows_read BIGINT DEFAULT 0,
    rows_loaded BIGINT DEFAULT 0,
    rows_rejected BIGINT DEFAULT 0,
    message TEXT
);

CREATE TABLE IF NOT EXISTS stg_kfd_transactions (
    run_id TEXT NOT NULL,
    source_row_number BIGINT NOT NULL,
    record_type TEXT NOT NULL,
    payload JSONB NOT NULL,
    PRIMARY KEY (run_id, source_row_number)
);

CREATE TABLE IF NOT EXISTS stg_kfd_classified (
    run_id TEXT NOT NULL,
    source_row_number BIGINT NOT NULL,
    record_type TEXT NOT NULL,
    payload JSONB NOT NULL,
    PRIMARY KEY (run_id, source_row_number)
);

CREATE TABLE IF NOT EXISTS household_cashflow_clean (
    transaction_id TEXT PRIMARY KEY,
    household_id TEXT NOT NULL,
    transaction_date DATE NOT NULL,
    amount NUMERIC NOT NULL,
    direction TEXT NOT NULL,
    signed_amount NUMERIC NOT NULL,
    original_category TEXT,
    standardised_category TEXT NOT NULL,
    region_id INTEGER,
    mode_of_payment TEXT NOT NULL,
    is_large_shock BOOLEAN NOT NULL DEFAULT FALSE,
    quality_flags TEXT,
    source_row_number BIGINT NOT NULL,
    loaded_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_stg_transactions_run
    ON stg_kfd_transactions (run_id);

CREATE INDEX IF NOT EXISTS idx_stg_classified_run_type
    ON stg_kfd_classified (run_id, record_type);

CREATE INDEX IF NOT EXISTS idx_clean_household_date
    ON household_cashflow_clean (household_id, transaction_date);
