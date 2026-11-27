SET NAMES utf8mb4;
CREATE TABLE IF NOT EXISTS work_ai_studio_sso_session (
 id CHAR(36) PRIMARY KEY, tenant_id BIGINT NOT NULL, user_id BIGINT NOT NULL,
 refresh_token_hash CHAR(64) NOT NULL, check_secret_hash CHAR(64) NOT NULL,
 engine_base_url VARCHAR(255) NOT NULL, expires_at DATETIME NOT NULL,
 created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
 KEY ix_sso_owner (tenant_id,user_id), KEY ix_sso_expiry (expires_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
INSERT INTO system_menu (id,name,permission,type,sort,parent_id,path,icon,component,component_name,status,visible,keep_alive,always_show,creator,updater,deleted) VALUES
(974004,'设计与发布应用','work:ai-studio:design',3,3,974001,'','','','',0,1,1,1,'1','1',0)
ON DUPLICATE KEY UPDATE id=id;
