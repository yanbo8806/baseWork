CREATE TABLE IF NOT EXISTS work_pipe_assistant_action (
 id VARCHAR(36) NOT NULL,
 tenant_id BIGINT NOT NULL,
 user_id BIGINT NOT NULL,
 tool VARCHAR(40) NOT NULL,
 payload JSON NOT NULL,
 status VARCHAR(16) NOT NULL DEFAULT 'PREVIEW',
 expires_at DATETIME NOT NULL,
 result JSON NULL,
 created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
 confirmed_at DATETIME NULL,
 PRIMARY KEY(id),
 KEY idx_pipe_assistant_owner(tenant_id,user_id,created_at),
 KEY idx_pipe_assistant_expiry(expires_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
