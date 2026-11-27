ALTER TABLE work_pipe_course
 ADD COLUMN course_type VARCHAR(12) NOT NULL DEFAULT 'SAFETY',
 ADD COLUMN role_name VARCHAR(100) NOT NULL DEFAULT '';

ALTER TABLE work_pipe_purchase_link
 ADD COLUMN approval_status INT NOT NULL DEFAULT -1,
 ADD COLUMN process_instance_id VARCHAR(64) NULL,
 ADD COLUMN submitted_by BIGINT NULL,
 ADD COLUMN approval_reason VARCHAR(500) NULL,
 ADD UNIQUE KEY uk_pipe_purchase_process(tenant_id,process_instance_id);

CREATE TABLE work_pipe_quality_scan (
 id CHAR(36) PRIMARY KEY,
 tenant_id BIGINT NOT NULL,
 user_id BIGINT NOT NULL,
 ledger_type VARCHAR(12) NOT NULL,
 filename VARCHAR(200) NOT NULL,
 created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
 KEY idx_pipe_scan_owner(tenant_id,user_id,ledger_type,created_at),
 CHECK(ledger_type IN ('INCOMING','PRODUCTION'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE work_pipe_quality_scan_review (
 tenant_id BIGINT NOT NULL,
 scan_id CHAR(36) NOT NULL,
 row_key VARCHAR(24) NOT NULL,
 record_id VARCHAR(36) NOT NULL,
 attachment_id CHAR(36) NULL,
 reviewer_id BIGINT NOT NULL,
 reviewed_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
 PRIMARY KEY(tenant_id,scan_id,row_key)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
