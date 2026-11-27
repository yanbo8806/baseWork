SET NAMES utf8mb4;
CREATE TABLE IF NOT EXISTS work_form_app (
 id CHAR(36) PRIMARY KEY, tenant_id BIGINT NOT NULL, owner_id BIGINT NOT NULL,
 name VARCHAR(120) NOT NULL, draft_json MEDIUMTEXT NOT NULL, revision INT NOT NULL DEFAULT 1,
 public_key VARCHAR(64) NOT NULL, published_json MEDIUMTEXT NULL, published_version INT NOT NULL DEFAULT 0,
 is_published TINYINT NOT NULL DEFAULT 0, publisher_id BIGINT NULL,
 created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP, updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
 UNIQUE KEY uk_form_public (public_key), KEY ix_form_owner (tenant_id,owner_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE TABLE IF NOT EXISTS work_form_submission (
 id CHAR(36) PRIMARY KEY, tenant_id BIGINT NOT NULL, app_id CHAR(36) NOT NULL,
 published_version INT NOT NULL, request_key VARCHAR(64) NOT NULL, input_hash CHAR(64) NOT NULL,
 answers_json MEDIUMTEXT NOT NULL, schema_json MEDIUMTEXT NOT NULL,
 process_instance_id VARCHAR(64) NULL, status VARCHAR(24) NOT NULL DEFAULT 'COLLECTED',
 created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
 UNIQUE KEY uk_form_submission (app_id,request_key), KEY ix_form_entries (tenant_id,app_id,created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
INSERT INTO system_menu (id,name,permission,type,sort,parent_id,path,icon,component,component_name,status,visible,keep_alive,always_show,creator,updater,deleted) VALUES
(975000,'低代码应用','',1,9,0,'/form-studio','ep:document-add','','',0,1,1,1,'1','1',0),
(975001,'表单与流程','work:forms:query',2,1,975000,'apps','ep:edit','work/forms/index','WorkFormStudio',0,1,1,1,'1','1',0),
(975002,'设计应用','work:forms:design',3,1,975001,'','','','',0,1,1,1,'1','1',0),
(975003,'发布应用','work:forms:publish',3,2,975001,'','','','',0,1,1,1,'1','1',0)
ON DUPLICATE KEY UPDATE id=id;
