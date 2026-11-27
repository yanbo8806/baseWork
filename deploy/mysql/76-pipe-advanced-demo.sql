SET NAMES utf8mb4;
-- Industry extensions. No demonstration records or real connector credentials in this migration.
ALTER TABLE work_pipe_trace_identity ADD COLUMN code_value VARCHAR(64) NULL, ADD COLUMN quantity DECIMAL(20,6) NOT NULL DEFAULT 1,
 ADD COLUMN scan_count BIGINT NOT NULL DEFAULT 0, ADD COLUMN first_scanned_at DATETIME NULL, ADD COLUMN last_scanned_at DATETIME NULL,
 ADD COLUMN revoke_reason VARCHAR(500) NULL, ADD COLUMN public_note VARCHAR(500) NOT NULL DEFAULT '', ADD COLUMN demo BOOLEAN NOT NULL DEFAULT FALSE,
 ADD UNIQUE KEY uk_pipe_public_code(code_value);
CREATE TABLE work_pipe_knowledge (
 id CHAR(36) PRIMARY KEY, tenant_id BIGINT NOT NULL, title VARCHAR(200) NOT NULL, version VARCHAR(50) NOT NULL,
 audience VARCHAR(30) NOT NULL, category VARCHAR(60) NOT NULL, content MEDIUMTEXT NOT NULL, filename VARCHAR(200) NULL,
 source_blob LONGBLOB NULL, source_hash CHAR(64) NULL, status VARCHAR(12) NOT NULL DEFAULT 'DRAFT', created_by BIGINT NOT NULL,
 created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP, published_at DATETIME NULL, revision INT NOT NULL DEFAULT 1,
 KEY idx_pipe_knowledge(tenant_id,status,audience), CHECK(status IN ('DRAFT','PUBLISHED','ARCHIVED'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE TABLE work_pipe_knowledge_chunk (
 tenant_id BIGINT NOT NULL, document_id CHAR(36) NOT NULL, ordinal INT NOT NULL, content TEXT NOT NULL,
 PRIMARY KEY(tenant_id,document_id,ordinal)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE TABLE work_pipe_capture (
 id CHAR(36) PRIMARY KEY, tenant_id BIGINT NOT NULL, created_by BIGINT NOT NULL, source_type VARCHAR(20) NOT NULL,
 transcript TEXT NOT NULL, customer_id BIGINT NULL, summary TEXT NOT NULL, next_action VARCHAR(1000) NOT NULL DEFAULT '',
 next_time DATETIME NULL, status VARCHAR(12) NOT NULL DEFAULT 'DRAFT', followup_id BIGINT NULL,
 created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP, confirmed_at DATETIME NULL, revision INT NOT NULL DEFAULT 1,
 KEY idx_pipe_capture(tenant_id,created_by,created_at), CHECK(status IN ('DRAFT','CONFIRMED'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE TABLE work_pipe_capacity (
 tenant_id BIGINT NOT NULL, machinery_id BIGINT NOT NULL, product_id BIGINT NOT NULL, units_per_hour DECIMAL(20,6) NOT NULL,
 setup_minutes INT NOT NULL DEFAULT 30, shift_start TIME NOT NULL DEFAULT '08:00:00', shift_end TIME NOT NULL DEFAULT '20:00:00',
 enabled BOOLEAN NOT NULL DEFAULT TRUE, PRIMARY KEY(tenant_id,machinery_id,product_id),
 CHECK(units_per_hour>0), CHECK(setup_minutes BETWEEN 0 AND 480), CHECK(shift_end>shift_start)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE TABLE work_pipe_schedule (
 id CHAR(36) PRIMARY KEY, tenant_id BIGINT NOT NULL, created_by BIGINT NOT NULL, status VARCHAR(12) NOT NULL DEFAULT 'DRAFT',
 input JSON NOT NULL, result JSON NOT NULL, created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP, confirmed_at DATETIME NULL,
 revision INT NOT NULL DEFAULT 1, CHECK(status IN ('DRAFT','CONFIRMED'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE TABLE work_pipe_gateway (
 id CHAR(36) PRIMARY KEY, tenant_id BIGINT NOT NULL, machinery_id BIGINT NOT NULL, name VARCHAR(120) NOT NULL,
 token_hash CHAR(64) NOT NULL, mode VARCHAR(12) NOT NULL, enabled BOOLEAN NOT NULL DEFAULT TRUE,
 temperature_limit DECIMAL(10,2) NOT NULL DEFAULT 220, responsible_user_id BIGINT NOT NULL,
 created_by BIGINT NOT NULL, created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
 KEY idx_pipe_gateway(tenant_id,machinery_id), CHECK(mode IN ('REAL','SIMULATED'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE TABLE work_pipe_telemetry (
 id CHAR(36) PRIMARY KEY, tenant_id BIGINT NOT NULL, gateway_id CHAR(36) NOT NULL, event_key VARCHAR(80) NOT NULL,
 observed_at DATETIME NOT NULL, received_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP, sample_hash CHAR(64) NOT NULL,
 output_counter DECIMAL(20,6) NOT NULL, energy_counter DECIMAL(20,6) NOT NULL, temperature DECIMAL(10,2) NOT NULL,
 state VARCHAR(12) NOT NULL, source_mode VARCHAR(12) NOT NULL, plan_id CHAR(36) NULL,
 UNIQUE KEY uk_pipe_telemetry(tenant_id,gateway_id,event_key), KEY idx_pipe_telemetry(tenant_id,gateway_id,observed_at),
 CHECK(state IN ('RUNNING','IDLE','FAULT'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE TABLE work_pipe_device_alarm (
 id CHAR(36) PRIMARY KEY, tenant_id BIGINT NOT NULL, gateway_id CHAR(36) NOT NULL, telemetry_id CHAR(36) NOT NULL,
 title VARCHAR(200) NOT NULL, status VARCHAR(12) NOT NULL DEFAULT 'OPEN', task_id CHAR(36) NULL,
 created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP, UNIQUE KEY uk_pipe_alarm(tenant_id,telemetry_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
INSERT INTO system_menu(id,name,permission,type,sort,parent_id,path,icon,component,component_name,status,visible,keep_alive,always_show) VALUES
 (972020,'应用拓展中心','pipe:query',2,3,972000,'advanced','ep:connection','pipe/advanced/index','PipeAdvanced',0,b'1',b'0',b'1'),
 (972021,'追溯标签管理','pipe:trace',3,21,972001,'','','','',0,b'1',b'0',b'1'),
 (972022,'知识资料管理','pipe:knowledge',3,22,972001,'','','','',0,b'1',b'0',b'1'),
 (972023,'快捷客户跟进','pipe:capture',3,23,972001,'','','','',0,b'1',b'0',b'1');
