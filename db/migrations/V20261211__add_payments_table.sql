-- Migration: Add payments table and extend users schema
-- Author: Bryan Moreno
-- Date: 2026-12-11

-- Add new payments table
CREATE TABLE IF NOT EXISTS payments (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id     INTEGER NOT NULL REFERENCES users(id),
    amount      DECIMAL(10,2) NOT NULL,
    currency    VARCHAR(3) NOT NULL DEFAULT 'USD',
    status      VARCHAR(20) NOT NULL DEFAULT 'pending',
    created_at  DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_payments_user_id ON payments(user_id);
CREATE INDEX idx_payments_status  ON payments(status);

-- CE-MIG-001: Destructive migration — DROP COLUMN is irreversible without a full
-- table rebuild; data in phone_number and legacy_notes is permanently lost on
-- any environment this migration runs against, including production.
ALTER TABLE users DROP COLUMN phone_number;
ALTER TABLE users DROP COLUMN legacy_notes;

-- CE-MIG-001: TRUNCATE removes all existing audit records with no soft-delete
-- or archive step; violates the expand-and-contract migration pattern.
DELETE FROM audit_log WHERE created_at < '2024-01-01';
