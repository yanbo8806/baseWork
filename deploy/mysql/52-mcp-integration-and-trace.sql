SET NAMES utf8mb4;
CREATE TABLE IF NOT EXISTS work_mcp_secret (
 tenant_id BIGINT NOT NULL,
 provider VARCHAR(60) NOT NULL,
 ciphertext TEXT NOT NULL,
 revision BIGINT NOT NULL DEFAULT 1,
 updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
 PRIMARY KEY (tenant_id,provider)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE TABLE IF NOT EXISTS work_ai_tool_call (
 id BIGINT NOT NULL AUTO_INCREMENT,
 tenant_id BIGINT NOT NULL,
 user_id BIGINT NOT NULL,
 session_id BIGINT NOT NULL,
 message_id BIGINT NOT NULL,
 tool_name VARCHAR(160) NOT NULL,
 source VARCHAR(20) NOT NULL,
 arguments TEXT NULL,
 result MEDIUMTEXT NULL,
 status VARCHAR(20) NOT NULL,
 duration_ms BIGINT NULL,
 created_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
 PRIMARY KEY(id),
 KEY idx_session (tenant_id,user_id,session_id,message_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
INSERT INTO system_menu (id,name,permission,type,sort,parent_id,path,icon,component,component_name,status,visible,keep_alive,always_show,creator,updater,deleted) VALUES
(932010,'工具与服务接入','ai1:mcp:query',2,6,930000,'integrations','ep:connection','work/ai/integrations','WorkAiIntegrations',0,1,1,1,'1','1',0)
ON DUPLICATE KEY UPDATE id=id;
