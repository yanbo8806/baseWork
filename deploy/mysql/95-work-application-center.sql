SET NAMES utf8mb4;
CREATE TABLE IF NOT EXISTS work_portal_app (
 id CHAR(36) PRIMARY KEY,tenant_id BIGINT NOT NULL,kind VARCHAR(16) NOT NULL,resource_id VARCHAR(64) NOT NULL,
 owner_id BIGINT NOT NULL,name VARCHAR(120) NOT NULL,description VARCHAR(600) NOT NULL DEFAULT '',
 state VARCHAR(16) NOT NULL DEFAULT 'DRAFT',access_mode VARCHAR(16) NOT NULL DEFAULT 'INTERNAL',
 binding_json MEDIUMTEXT NOT NULL,version_label VARCHAR(100) NOT NULL DEFAULT '',revision INT NOT NULL DEFAULT 1,
 publisher_id BIGINT NULL,published_at DATETIME NULL,created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
 updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
 UNIQUE KEY uq_portal_resource(tenant_id,kind,resource_id),KEY ix_portal_apps(tenant_id,state)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE TABLE IF NOT EXISTS work_portal_grant (
 entry_id CHAR(36) NOT NULL,tenant_id BIGINT NOT NULL,subject_type VARCHAR(12) NOT NULL,subject_id BIGINT NOT NULL,
 can_use TINYINT NOT NULL DEFAULT 0,can_design TINYINT NOT NULL DEFAULT 0,can_data TINYINT NOT NULL DEFAULT 0,
 can_publish TINYINT NOT NULL DEFAULT 0,use_mode VARCHAR(8) NOT NULL DEFAULT 'WRITE',data_scope VARCHAR(8) NOT NULL DEFAULT 'OWN',
 PRIMARY KEY(entry_id,subject_type,subject_id),KEY ix_portal_subject(tenant_id,subject_type,subject_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE TABLE IF NOT EXISTS work_form_submitter (
 submission_id CHAR(36) PRIMARY KEY,tenant_id BIGINT NOT NULL,form_id CHAR(36) NOT NULL,entry_id CHAR(36) NOT NULL,
 user_id BIGINT NOT NULL,created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,KEY ix_submitter(tenant_id,user_id,form_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE TABLE IF NOT EXISTS work_portal_request (
 id CHAR(36) PRIMARY KEY,tenant_id BIGINT NOT NULL,entry_id CHAR(36) NOT NULL,user_id BIGINT NOT NULL,
 kind VARCHAR(16) NOT NULL,resource_id VARCHAR(64) NOT NULL,title VARCHAR(200) NOT NULL,
 created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
 UNIQUE KEY uq_portal_request(tenant_id,entry_id,user_id,kind,resource_id),KEY ix_portal_mine(tenant_id,user_id,created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE TABLE IF NOT EXISTS work_portal_audit (
 id BIGINT PRIMARY KEY AUTO_INCREMENT,tenant_id BIGINT NOT NULL,entry_id CHAR(36) NOT NULL,actor_id BIGINT NOT NULL,
 action VARCHAR(80) NOT NULL,details_json MEDIUMTEXT NOT NULL,created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
 KEY ix_portal_audit(tenant_id,entry_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE TABLE IF NOT EXISTS work_portal_ai_run (
 id CHAR(36) PRIMARY KEY,tenant_id BIGINT NOT NULL,entry_id CHAR(36) NOT NULL,user_id BIGINT NOT NULL,
 request_key VARCHAR(80) NOT NULL,input_hash CHAR(64) NOT NULL,message TEXT NOT NULL,binding_json MEDIUMTEXT NOT NULL,
 ticket_hash CHAR(64) NULL,context_json MEDIUMTEXT NULL,state VARCHAR(16) NOT NULL DEFAULT 'QUEUED',result_json MEDIUMTEXT NULL,error_message VARCHAR(500) NULL,
 created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
 UNIQUE KEY uq_portal_ai(tenant_id,user_id,request_key),KEY ix_portal_ai_queue(state,created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
INSERT INTO system_menu(id,name,permission,type,sort,parent_id,path,icon,component,component_name,status,visible,keep_alive,always_show,creator,updater,deleted) VALUES
(977000,'应用中心','work:portal:use',2,2,0,'/app-center','ep:grid','work/appliance/Portal','WorkAppCenter',0,1,1,1,'1','1',0),
(977001,'应用发布与分发','work:portal:publish',3,1,977000,'','','','',0,1,1,1,'1','1',0)
ON DUPLICATE KEY UPDATE id=id;
