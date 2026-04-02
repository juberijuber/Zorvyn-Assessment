-- Finance Dashboard Schema
-- Run once on initial setup (idempotent via IF NOT EXISTS)

CREATE TABLE IF NOT EXISTS users (
    id          SERIAL PRIMARY KEY,
    name        VARCHAR(100) NOT NULL,
    email       VARCHAR(150) UNIQUE NOT NULL,
    password    TEXT NOT NULL,
    role        VARCHAR(20) NOT NULL DEFAULT 'viewer'
                    CHECK (role IN ('viewer', 'analyst', 'admin')),
    status      VARCHAR(20) NOT NULL DEFAULT 'active'
                    CHECK (status IN ('active', 'inactive')),
    created_at  TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at  TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS financial_records (
    id          SERIAL PRIMARY KEY,
    created_by  INTEGER REFERENCES users(id) ON DELETE SET NULL,
    amount      NUMERIC(15, 2) NOT NULL CHECK (amount > 0),
    type        VARCHAR(20) NOT NULL CHECK (type IN ('income', 'expense')),
    category    VARCHAR(100) NOT NULL,
    date        DATE NOT NULL,
    notes       TEXT,
    is_deleted  BOOLEAN NOT NULL DEFAULT FALSE,
    created_at  TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at  TIMESTAMP NOT NULL DEFAULT NOW()
);

-- Index for common filter queries
CREATE INDEX IF NOT EXISTS idx_records_type     ON financial_records(type)     WHERE is_deleted = FALSE;
CREATE INDEX IF NOT EXISTS idx_records_category ON financial_records(category) WHERE is_deleted = FALSE;
CREATE INDEX IF NOT EXISTS idx_records_date     ON financial_records(date)     WHERE is_deleted = FALSE;
CREATE INDEX IF NOT EXISTS idx_records_deleted  ON financial_records(is_deleted);
