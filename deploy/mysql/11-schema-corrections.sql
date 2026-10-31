-- Work schema v1 corrections derived from service state transitions, safe on existing data.
ALTER TABLE crm_business MODIFY COLUMN end_status INT NULL DEFAULT NULL;
UPDATE crm_business SET end_status = NULL WHERE end_status = 0;
ALTER TABLE crm_contract MODIFY COLUMN audit_status INT NOT NULL DEFAULT 0;
ALTER TABLE crm_receivable MODIFY COLUMN audit_status INT NOT NULL DEFAULT 0;
