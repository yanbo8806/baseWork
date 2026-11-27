SET NAMES utf8mb4;
CREATE TABLE IF NOT EXISTS work_form_connector (
 app_id CHAR(36) PRIMARY KEY, tenant_id BIGINT NOT NULL, user_id BIGINT NOT NULL,
 token_hash CHAR(64) NOT NULL, created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
 UNIQUE KEY uk_form_connector_token (token_hash)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
