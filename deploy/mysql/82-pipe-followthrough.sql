CREATE TABLE work_pipe_order_delivery (
 tenant_id BIGINT NOT NULL, order_id BIGINT NOT NULL, due_date DATE NOT NULL,
 remark VARCHAR(1000) NOT NULL, revision INT NOT NULL DEFAULT 1, updated_by BIGINT NOT NULL, updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
 PRIMARY KEY(tenant_id,order_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE TABLE work_pipe_quality_case (
 id CHAR(36) NOT NULL, tenant_id BIGINT NOT NULL, source_type VARCHAR(16) NOT NULL, source_id CHAR(36) NOT NULL,
 title VARCHAR(200) NOT NULL, owner_user_id BIGINT NOT NULL, due_date DATE NOT NULL,
 status VARCHAR(20) NOT NULL DEFAULT 'OPEN', cause_note VARCHAR(2000) NOT NULL DEFAULT '', action_note VARCHAR(2000) NOT NULL DEFAULT '', review_note VARCHAR(2000) NOT NULL DEFAULT '',
 created_by BIGINT NOT NULL, created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP, submitted_at DATETIME NULL, reviewed_by BIGINT NULL, reviewed_at DATETIME NULL, revision INT NOT NULL DEFAULT 1,
 PRIMARY KEY(id), UNIQUE KEY uk_pipe_quality_source(tenant_id,source_type,source_id), KEY idx_pipe_quality_owner(tenant_id,owner_user_id,status,due_date),
 CHECK(source_type IN ('PRODUCTION','INCOMING')), CHECK(status IN ('OPEN','PENDING_REVIEW','RETURNED','CLOSED'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
