-- B1 reconciliation output database. App-owned tables only.
-- Source dataset tables are never created or modified here.

CREATE TABLE IF NOT EXISTS merchants (
    merchant_id   TEXT PRIMARY KEY,
    trade_name    TEXT NOT NULL,
    business_type TEXT NOT NULL,
    channels_json TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS import_batches (
    batch_id        TEXT PRIMARY KEY,
    dataset_hash    TEXT NOT NULL,
    as_of_date      TEXT NOT NULL,
    imported_at     TEXT NOT NULL,
    row_counts_json TEXT NOT NULL,
    status          TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS reconciliation_results (
    order_id                  TEXT NOT NULL,
    merchant_id               TEXT NOT NULL,
    channel_code              TEXT NOT NULL,
    provider_code             TEXT NOT NULL,
    method_code               TEXT NOT NULL,
    rail_code                 TEXT NOT NULL,
    contract_id               TEXT,
    order_time                TEXT NOT NULL,
    gmv_vnd                   INTEGER NOT NULL,
    seller_basis_vnd          INTEGER NOT NULL,
    customer_payable_vnd      INTEGER NOT NULL,
    processing_fee_vnd        INTEGER,
    commission_vnd            INTEGER,
    withholding_vnd           INTEGER,
    shipping_merchant_vnd     INTEGER NOT NULL,
    contractual_net_vnd       INTEGER,
    estimated_net_vnd         INTEGER,
    rail_assumption           INTEGER NOT NULL,
    expected_payout_date      TEXT,
    actual_net_vnd            INTEGER NOT NULL,
    open_exposure_vnd         INTEGER NOT NULL,
    root_cause_code           TEXT NOT NULL,
    is_exception              INTEGER NOT NULL,
    priority                  TEXT NOT NULL,
    owner_team                TEXT NOT NULL,
    approval_level            INTEGER NOT NULL,
    approval_status           TEXT NOT NULL,
    changes_books             INTEGER NOT NULL,
    evidence_json             TEXT NOT NULL,
    contributing_signals_json TEXT NOT NULL,
    rule_version              TEXT NOT NULL,
    contract_version          TEXT NOT NULL,
    as_of_date                TEXT NOT NULL,
    computed_at               TEXT NOT NULL,
    PRIMARY KEY (order_id, rule_version, as_of_date)
);

CREATE INDEX IF NOT EXISTS idx_results_merchant
    ON reconciliation_results (merchant_id, channel_code);

CREATE TABLE IF NOT EXISTS evidence_links (
    order_id         TEXT NOT NULL,
    merchant_id      TEXT NOT NULL,
    source_table     TEXT NOT NULL,
    source_record_id TEXT NOT NULL,
    evidence_type    TEXT NOT NULL,
    amount_vnd       INTEGER,
    match_method     TEXT NOT NULL,
    as_of_date       TEXT NOT NULL,
    PRIMARY KEY (order_id, source_table, source_record_id, evidence_type, as_of_date)
);

CREATE INDEX IF NOT EXISTS idx_evidence_order ON evidence_links (order_id);
CREATE INDEX IF NOT EXISTS idx_evidence_order_asof ON evidence_links (order_id, as_of_date);

CREATE TABLE IF NOT EXISTS merchant_channel_kpis (
    merchant_id          TEXT NOT NULL,
    channel_code         TEXT NOT NULL,
    orders               INTEGER NOT NULL,
    matched_orders       INTEGER NOT NULL,
    in_transit_orders    INTEGER NOT NULL,
    match_rate           REAL NOT NULL,
    gross_vnd            INTEGER NOT NULL,
    deductions_vnd       INTEGER NOT NULL,
    effective_fee_rate   REAL,
    avg_settlement_days  REAL,
    open_discrepancies   INTEGER NOT NULL,
    open_exposure_vnd    INTEGER NOT NULL,
    positive_exposure_vnd INTEGER NOT NULL,
    negative_exposure_vnd INTEGER NOT NULL,
    as_of_date           TEXT NOT NULL,
    PRIMARY KEY (merchant_id, channel_code, as_of_date)
);

CREATE TABLE IF NOT EXISTS merchant_ageing (
    merchant_id  TEXT NOT NULL,
    bucket       TEXT NOT NULL,
    exposure_vnd INTEGER NOT NULL,
    order_count  INTEGER NOT NULL,
    as_of_date   TEXT NOT NULL,
    PRIMARY KEY (merchant_id, bucket, as_of_date)
);

CREATE TABLE IF NOT EXISTS non_revenue_summary (
    merchant_id TEXT NOT NULL,
    kind        TEXT NOT NULL,
    label       TEXT NOT NULL,
    amount_vnd  INTEGER NOT NULL,
    as_of_date  TEXT NOT NULL,
    PRIMARY KEY (merchant_id, kind, label, as_of_date)
);

CREATE TABLE IF NOT EXISTS action_proposals (
    action_id       TEXT PRIMARY KEY,
    order_id        TEXT NOT NULL,
    merchant_id     TEXT NOT NULL,
    root_cause_code TEXT NOT NULL,
    amount_vnd      INTEGER NOT NULL,
    owner_team      TEXT NOT NULL,
    approval_level  INTEGER NOT NULL,
    changes_books   INTEGER NOT NULL,
    status          TEXT NOT NULL,
    evidence_json   TEXT NOT NULL,
    created_at      TEXT NOT NULL,
    rule_version    TEXT NOT NULL,
    as_of_date      TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_proposals_asof_rule
    ON action_proposals (as_of_date, rule_version);

-- Created empty for B2/B3 compatibility. B1 never writes invented rows.
CREATE TABLE IF NOT EXISTS audit_logs (
    audit_id              TEXT PRIMARY KEY,
    at                    TEXT NOT NULL,
    actor                 TEXT NOT NULL,
    action                TEXT NOT NULL,
    order_id              TEXT NOT NULL,
    merchant_id           TEXT NOT NULL,
    source_record_ids_json TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_audit_merchant_at
    ON audit_logs (merchant_id, at);

CREATE TABLE IF NOT EXISTS merchant_consents (
    consent_id          TEXT PRIMARY KEY,
    merchant_id         TEXT NOT NULL,
    representative_name TEXT NOT NULL,
    purpose             TEXT NOT NULL,
    status              TEXT NOT NULL,
    at                  TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_consent_merchant_at
    ON merchant_consents (merchant_id, at);

CREATE TABLE IF NOT EXISTS ai_analyses (
    analysis_id  TEXT PRIMARY KEY,
    order_id     TEXT NOT NULL,
    merchant_id  TEXT NOT NULL,
    created_at   TEXT NOT NULL,
    model        TEXT NOT NULL,
    payload_json TEXT NOT NULL
);

-- Package 3 persistent ops tables (NEVER wiped by ReconciliationStore.persist)
CREATE TABLE IF NOT EXISTS merchant_policies (
    merchant_id     TEXT PRIMARY KEY,
    approval_policy TEXT NOT NULL,
    updated_at      TEXT NOT NULL,
    updated_by      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS order_approvals (
    approval_id           TEXT PRIMARY KEY,
    order_id              TEXT NOT NULL,
    merchant_id           TEXT NOT NULL,
    approval_policy       TEXT NOT NULL,
    step                  INTEGER NOT NULL,
    status                TEXT NOT NULL,
    approver_1            TEXT NOT NULL,
    approver_2            TEXT,
    expected_exposure_vnd INTEGER NOT NULL,
    note                  TEXT NOT NULL,
    idempotency_key       TEXT UNIQUE,
    created_at            TEXT NOT NULL,
    updated_at            TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_order_approvals_order
    ON order_approvals (merchant_id, order_id, created_at);

CREATE TABLE IF NOT EXISTS order_case_closures (
    closure_id        TEXT PRIMARY KEY,
    order_id          TEXT NOT NULL UNIQUE,
    merchant_id       TEXT NOT NULL,
    root_cause_code   TEXT NOT NULL,
    open_exposure_vnd INTEGER NOT NULL,
    reason            TEXT NOT NULL,
    confirmed_step2   INTEGER NOT NULL,
    closed_by         TEXT NOT NULL,
    closed_at         TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_case_closures_merchant
    ON order_case_closures (merchant_id, closed_at);

CREATE TABLE IF NOT EXISTS simulated_orders (
    order_id             TEXT PRIMARY KEY,
    merchant_id          TEXT NOT NULL,
    channel_code         TEXT NOT NULL,
    order_time           TEXT NOT NULL,
    as_of_date           TEXT NOT NULL,
    gmv_vnd              INTEGER NOT NULL,
    customer_payable_vnd INTEGER NOT NULL,
    open_exposure_vnd    INTEGER NOT NULL,
    root_cause_code      TEXT NOT NULL,
    is_exception         INTEGER NOT NULL,
    priority             TEXT NOT NULL,
    approval_level       INTEGER NOT NULL,
    approval_status      TEXT NOT NULL,
    changes_books        INTEGER NOT NULL,
    owner_team           TEXT NOT NULL,
    is_simulated         INTEGER NOT NULL DEFAULT 1,
    batch_id             TEXT NOT NULL,
    created_at           TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_simulated_orders_merchant
    ON simulated_orders (merchant_id, as_of_date);

CREATE TABLE IF NOT EXISTS alert_dispatches (
    dispatch_id   TEXT PRIMARY KEY,
    merchant_id   TEXT NOT NULL,
    channel       TEXT NOT NULL,
    dedupe_key    TEXT NOT NULL,
    status        TEXT NOT NULL,
    summary_text  TEXT NOT NULL,
    dispatched_at TEXT NOT NULL,
    actor         TEXT NOT NULL,
    UNIQUE (merchant_id, dedupe_key)
);

CREATE INDEX IF NOT EXISTS idx_alert_dispatches_merchant
    ON alert_dispatches (merchant_id, dispatched_at);
