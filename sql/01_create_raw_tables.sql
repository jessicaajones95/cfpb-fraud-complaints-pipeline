-- Raw layer: one row per complaint, every source column kept as text,
-- plus metadata columns that say where the row came from.
CREATE TABLE IF NOT EXISTS raw.complaints (
    date_received                 TEXT,
    product                       TEXT,
    sub_product                   TEXT,
    issue                         TEXT,
    sub_issue                     TEXT,
    company_public_response       TEXT,
    company                       TEXT,
    state                         TEXT,
    zip_code                      TEXT,
    tags                          TEXT,
    submitted_via                 TEXT,
    date_sent_to_company          TEXT,
    company_response_to_consumer  TEXT,
    timely_response               TEXT,
    complaint_id                  TEXT,
    -- metadata, added by the loader (not in the source file)
    source_file                   TEXT NOT NULL,
    source_day                    DATE NOT NULL,
    loaded_at                     TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- Audit layer: one row per attempted load of one day's file.
CREATE TABLE IF NOT EXISTS audit.load_log (
    load_id       BIGSERIAL PRIMARY KEY,
    source_file   TEXT NOT NULL,
    source_day    DATE NOT NULL,
    rows_in_file  INTEGER NOT NULL,
    rows_loaded   INTEGER NOT NULL,
    status        TEXT NOT NULL,
    loaded_at     TIMESTAMPTZ NOT NULL DEFAULT now()
);

SELECT table_schema, table_name
FROM information_schema.tables
WHERE table_schema IN ('raw', 'audit');
