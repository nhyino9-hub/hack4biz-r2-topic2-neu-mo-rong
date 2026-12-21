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
    action_id              TEXT PRIMARY KEY,
    order_id               TEXT NOT NULL,
    merchant_id            TEXT NOT NULL,
    root_cause_code        TEXT NOT NULL,
    amount_vnd             INTEGER NOT NULL,
    owner_team             TEXT NOT NULL,
    approval_level         INTEGER NOT NULL,
    changes_books          INTEGER NOT NULL,
    status                 TEXT NOT NULL,
    evidence_json          TEXT NOT NULL,
    created_at             TEXT NOT NULL,
    rule_version           TEXT NOT NULL,
    as_of_date             TEXT NOT NULL,
    submitted_by_actor_id  TEXT,
    submitted_at           TEXT,
    decided_at             TEXT,
    rejection_reason       TEXT,
    version                INTEGER NOT NULL DEFAULT 1,
    stale                  INTEGER NOT NULL DEFAULT 0,
    stale_at               TEXT,
    superseded_by_action_id TEXT
);

CREATE INDEX IF NOT EXISTS idx_proposals_asof_rule
    ON action_proposals (as_of_date, rule_version);

CREATE TABLE IF NOT EXISTS proposal_decisions (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    action_id  TEXT NOT NULL,
    level      INTEGER NOT NULL,
    actor_id   TEXT NOT NULL,
    decision   TEXT NOT NULL,
    note       TEXT,
    created_at TEXT NOT NULL,
    UNIQUE(action_id, level)
);

CREATE TABLE IF NOT EXISTS demo_actors (
    actor_id     TEXT PRIMARY KEY,
    display_name TEXT NOT NULL,
    role         TEXT NOT NULL,
    merchant_id  TEXT NOT NULL,
    role_id      TEXT
);

CREATE TABLE IF NOT EXISTS merchant_roles (
    role_id     TEXT PRIMARY KEY,
    merchant_id TEXT NOT NULL,
    name        TEXT NOT NULL,
    is_template INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS role_permissions (
    role_id    TEXT NOT NULL,
    permission TEXT NOT NULL,
    PRIMARY KEY (role_id, permission)
);

CREATE TABLE IF NOT EXISTS merchant_approval_policy (
    merchant_id TEXT PRIMARY KEY,
    policy      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS idempotency_keys (
    actor_id           TEXT NOT NULL,
    endpoint           TEXT NOT NULL,
    key                TEXT NOT NULL,
    request_hash       TEXT NOT NULL,
    response_status    INTEGER NOT NULL,
    response_body_json TEXT NOT NULL,
    created_at         TEXT NOT NULL,
    PRIMARY KEY (actor_id, endpoint, key)
);

CREATE TABLE IF NOT EXISTS wait_confirmations (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id    TEXT NOT NULL,
    merchant_id TEXT NOT NULL,
    actor_id    TEXT NOT NULL,
    note        TEXT,
    created_at  TEXT NOT NULL
);

-- Created empty for B2/B3 compatibility. B1 never writes invented rows.
CREATE TABLE IF NOT EXISTS audit_logs (
    audit_id              TEXT PRIMARY KEY,
    at                    TEXT NOT NULL,
    actor                 TEXT NOT NULL,
    action                TEXT NOT NULL,
    order_id              TEXT,
    merchant_id           TEXT NOT NULL,
    source_record_ids_json TEXT NOT NULL,
    role                  TEXT,
    action_id             TEXT,
    before_status         TEXT,
    after_status          TEXT,
    reason                TEXT,
    idempotency_key       TEXT
);

CREATE INDEX IF NOT EXISTS idx_audit_merchant_at
    ON audit_logs (merchant_id, at);

CREATE TABLE IF NOT EXISTS merchant_consents (
    merchant_id TEXT NOT NULL,
    purpose     TEXT NOT NULL,
    granted     INTEGER NOT NULL DEFAULT 0,
    updated_by  TEXT,
    updated_at  TEXT,
    PRIMARY KEY (merchant_id, purpose)
);

CREATE TABLE IF NOT EXISTS ai_analyses (
    analysis_id  TEXT PRIMARY KEY,
    order_id     TEXT NOT NULL,
    merchant_id  TEXT NOT NULL,
    created_at   TEXT NOT NULL,
    model        TEXT NOT NULL,
    payload_json TEXT NOT NULL
);
