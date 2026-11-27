SET NAMES utf8mb4;
CREATE TABLE IF NOT EXISTS work_workspace_app (
 id CHAR(36) PRIMARY KEY,tenant_id BIGINT NOT NULL,owner_id BIGINT NOT NULL,name VARCHAR(120) NOT NULL,
 schema_json MEDIUMTEXT NOT NULL,published_json MEDIUMTEXT NULL,revision INT NOT NULL DEFAULT 1,published_version INT NOT NULL DEFAULT 0,
 created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
 KEY ix_workspace_owner(tenant_id,owner_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE TABLE IF NOT EXISTS work_workspace_record (
 id CHAR(36) PRIMARY KEY,tenant_id BIGINT NOT NULL,app_id CHAR(36) NOT NULL,owner_id BIGINT NOT NULL,
 data_json MEDIUMTEXT NOT NULL,revision INT NOT NULL DEFAULT 1,
 created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
 KEY ix_workspace_record(tenant_id,app_id,owner_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE TABLE IF NOT EXISTS work_workspace_report (
 id CHAR(36) PRIMARY KEY,tenant_id BIGINT NOT NULL,owner_id BIGINT NOT NULL,source_id CHAR(36) NOT NULL,title VARCHAR(160) NOT NULL,
 status VARCHAR(24) NOT NULL DEFAULT 'QUEUED',snapshot_json MEDIUMTEXT NOT NULL,result_json MEDIUMTEXT NULL,error_message VARCHAR(255) NULL,
 request_key VARCHAR(64) NOT NULL,include_ai TINYINT NOT NULL DEFAULT 0,
 created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
 UNIQUE KEY uk_workspace_report(tenant_id,owner_id,request_key),KEY ix_report_queue(status,created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
INSERT INTO system_menu (id,name,permission,type,sort,parent_id,path,icon,component,component_name,status,visible,keep_alive,always_show,creator,updater,deleted) VALUES
(976000,'开发与数据中心','',1,10,0,'workspace','ep:cpu','','',0,1,1,1,'1','1',0),
(976001,'一体机工作空间','work:workspace:query',2,1,976000,'home','ep:grid','work/appliance/index','WorkAppliance',0,1,1,1,'1','1',0),
(976002,'搭建与管理数据','work:workspace:design',3,1,976001,'','','','',0,1,1,1,'1','1',0),
(976003,'生成调研报告','work:workspace:report',3,2,976001,'','','','',0,1,1,1,'1','1',0),
(976004,'数据库与BI作者','work:workspace:tools',3,3,976001,'','','','',0,1,1,1,'1','1',0)
ON DUPLICATE KEY UPDATE id=id;
