SET NAMES utf8mb4;
CREATE TABLE IF NOT EXISTS work_workspace_member (
 tenant_id BIGINT NOT NULL,app_id CHAR(36) NOT NULL,user_id BIGINT NOT NULL,role VARCHAR(16) NOT NULL,row_scope VARCHAR(8) NOT NULL DEFAULT 'ALL',
 created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,PRIMARY KEY(app_id,user_id),KEY ix_ws_member(tenant_id,user_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE TABLE IF NOT EXISTS work_workspace_model (
 app_id CHAR(36) PRIMARY KEY,tenant_id BIGINT NOT NULL,draft_json MEDIUMTEXT NOT NULL,published_json MEDIUMTEXT NULL,
 revision INT NOT NULL DEFAULT 1,published_version INT NOT NULL DEFAULT 0,updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE TABLE IF NOT EXISTS work_workspace_release (
 app_id CHAR(36) NOT NULL,tenant_id BIGINT NOT NULL,version INT NOT NULL,definition_json MEDIUMTEXT NOT NULL,publisher_id BIGINT NOT NULL,
 created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,PRIMARY KEY(app_id,version)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE TABLE IF NOT EXISTS work_workspace_row (
 id CHAR(36) PRIMARY KEY,tenant_id BIGINT NOT NULL,app_id CHAR(36) NOT NULL,entity_key VARCHAR(48) NOT NULL,owner_id BIGINT NOT NULL,
 data_json MEDIUMTEXT NOT NULL,revision INT NOT NULL DEFAULT 1,process_id VARCHAR(64) NULL,workflow_state VARCHAR(16) NOT NULL DEFAULT 'DRAFT',
 created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
 KEY ix_ws_entity(tenant_id,app_id,entity_key,owner_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE TABLE IF NOT EXISTS work_workspace_link (
 source_id CHAR(36) NOT NULL,field_key VARCHAR(48) NOT NULL,target_id CHAR(36) NOT NULL,tenant_id BIGINT NOT NULL,app_id CHAR(36) NOT NULL,
 PRIMARY KEY(source_id,field_key),KEY ix_ws_link_target(target_id),
 CONSTRAINT fk_ws_link_source FOREIGN KEY(source_id) REFERENCES work_workspace_row(id),
 CONSTRAINT fk_ws_link_target FOREIGN KEY(target_id) REFERENCES work_workspace_row(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE TABLE IF NOT EXISTS work_workspace_audit (
 id BIGINT PRIMARY KEY AUTO_INCREMENT,tenant_id BIGINT NOT NULL,app_id CHAR(36) NOT NULL,actor_id BIGINT NOT NULL,action VARCHAR(48) NOT NULL,
 resource_id VARCHAR(64) NOT NULL,details_json MEDIUMTEXT NOT NULL,created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,KEY ix_ws_audit(tenant_id,app_id,id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE TABLE IF NOT EXISTS work_workspace_document (
 id CHAR(36) PRIMARY KEY,tenant_id BIGINT NOT NULL,app_id CHAR(36) NOT NULL,owner_id BIGINT NOT NULL,title VARCHAR(160) NOT NULL,
 filename VARCHAR(200) NOT NULL,sha256 CHAR(64) NOT NULL,content MEDIUMTEXT NOT NULL,source_blob MEDIUMBLOB NULL,created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
 KEY ix_ws_document(tenant_id,app_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE TABLE IF NOT EXISTS work_workspace_report_review (
 report_id CHAR(36) PRIMARY KEY,tenant_id BIGINT NOT NULL,app_id CHAR(36) NULL,revision INT NOT NULL DEFAULT 1,state VARCHAR(16) NOT NULL DEFAULT 'DRAFT',
 edited_text MEDIUMTEXT NULL,reviewer_id BIGINT NULL,review_note VARCHAR(2000) NULL,updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE TABLE IF NOT EXISTS work_workspace_tool_grant (
 tenant_id BIGINT NOT NULL,user_id BIGINT NOT NULL,bi_role VARCHAR(12) NOT NULL DEFAULT 'NONE',database_role VARCHAR(12) NOT NULL DEFAULT 'NONE',
 updated_by BIGINT NOT NULL,updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,PRIMARY KEY(tenant_id,user_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
INSERT INTO system_menu(id,name,permission,type,sort,parent_id,path,icon,component,component_name,status,visible,keep_alive,always_show,creator,updater,deleted) VALUES
(976005,'应用成员与发布','work:workspace:manage',3,4,976001,'','','','',0,1,1,1,'1','1',0),
(976006,'资料研究与报告复核','work:workspace:research',3,5,976001,'','','','',0,1,1,1,'1','1',0)
ON DUPLICATE KEY UPDATE id=id;
