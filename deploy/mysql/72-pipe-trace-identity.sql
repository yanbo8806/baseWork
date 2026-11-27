SET NAMES utf8mb4;
-- Reserved identity relation for phase-two authenticity labels. No public verification endpoint or generated labels.
CREATE TABLE work_pipe_trace_identity (
 tenant_id BIGINT NOT NULL, identity_id CHAR(36) NOT NULL, report_id CHAR(36) NOT NULL,
 identity_kind VARCHAR(20) NOT NULL, code_hash CHAR(64) NULL, serial_no VARCHAR(100) NULL,
 status VARCHAR(12) NOT NULL DEFAULT 'RESERVED', issued_at DATETIME NULL, revoked_at DATETIME NULL,
 created_by BIGINT NOT NULL, created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
 PRIMARY KEY(tenant_id,identity_id), UNIQUE KEY uk_pipe_trace_hash(tenant_id,code_hash),
 KEY idx_pipe_trace_batch(tenant_id,report_id),
 CONSTRAINT fk_pipe_trace_report FOREIGN KEY(tenant_id,report_id) REFERENCES work_pipe_report(tenant_id,id),
 CHECK(status IN ('RESERVED','ISSUED','REVOKED'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
