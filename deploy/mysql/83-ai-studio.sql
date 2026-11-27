SET NAMES utf8mb4;
CREATE TABLE IF NOT EXISTS work_ai_studio_config (
 tenant_id BIGINT PRIMARY KEY, base_url VARCHAR(255) NOT NULL, enabled TINYINT NOT NULL DEFAULT 1,
 model_label VARCHAR(128) NOT NULL DEFAULT 'Qwen3 4B 本地演示模型', updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE TABLE IF NOT EXISTS work_ai_studio_run (
 id CHAR(36) PRIMARY KEY, tenant_id BIGINT NOT NULL, user_id BIGINT NOT NULL, application_code VARCHAR(32) NOT NULL,
 request_key VARCHAR(80) NOT NULL, input_hash CHAR(64) NOT NULL, input_text TEXT NOT NULL, customer_id BIGINT NULL,
 status VARCHAR(32) NOT NULL, result_json MEDIUMTEXT NULL, error_message VARCHAR(255) NULL,
 ticket_hash CHAR(64) NULL, connector_called_at DATETIME NULL, followup_id BIGINT NULL,
 confirmed_content TEXT NULL, confirmed_next_time DATETIME NULL,
 created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP, updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
 UNIQUE KEY uk_ai_run_request (tenant_id,user_id,request_key), KEY ix_ai_run_owner (tenant_id,user_id,created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
INSERT INTO system_menu (id,name,permission,type,sort,parent_id,path,icon,component,component_name,status,visible,keep_alive,always_show,creator,updater,deleted) VALUES
(974000,'AI 应用工作台','',1,8,0,'ai-studio','ep:connection','','',0,1,1,1,'1','1',0),
(974001,'应用中心','work:ai-studio:query',2,1,974000,'apps','ep:magic-stick','work/ai-studio/index','WorkAiStudio',0,1,1,1,'1','1',0),
(974002,'运行应用','work:ai-studio:run',3,1,974001,'','','','',0,1,1,1,'1','1',0),
(974003,'引擎配置','work:ai-studio:configure',3,2,974001,'','','','',0,1,1,1,'1','1',0)
ON DUPLICATE KEY UPDATE id=id;
