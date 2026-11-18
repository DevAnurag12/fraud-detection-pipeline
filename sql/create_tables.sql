CREATE TABLE IF NOT EXISTS checked_payments (
    payment_id   TEXT PRIMARY KEY,
    card_id      BIGINT NOT NULL,
    event_time   TIMESTAMP NOT NULL,
    amount       NUMERIC(10,2) NOT NULL,
    merchant     TEXT,
    category     TEXT,
    risk_score   REAL NOT NULL,
    verdict      TEXT NOT NULL CHECK (verdict IN ('approve', 'ask_proof', 'flag')),
    reasons      TEXT,
    received_at  TIMESTAMPTZ NOT NULL,
    scored_at    TIMESTAMPTZ NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_checked_event_time ON checked_payments (event_time);
CREATE INDEX IF NOT EXISTS idx_checked_verdict ON checked_payments (verdict);

CREATE TABLE IF NOT EXISTS true_labels (
    payment_id  TEXT PRIMARY KEY,
    is_fraud    SMALLINT NOT NULL CHECK (is_fraud IN (0, 1))
);