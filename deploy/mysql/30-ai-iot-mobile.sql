-- Work phase 2. Independently authored simulation and AI execution data; no vendor SQL attachments.
SET NAMES utf8mb4;

CREATE TABLE IF NOT EXISTS work_ai_report (
  id BIGINT NOT NULL AUTO_INCREMENT,
  tenant_id BIGINT NOT NULL,
  user_id BIGINT NOT NULL,
  kind VARCHAR(24) NOT NULL,
  question VARCHAR(1200) NOT NULL,
  status VARCHAR(20) NOT NULL DEFAULT 'pending',
  model VARCHAR(160) NOT NULL,
  snapshot LONGTEXT NOT NULL,
  answer LONGTEXT NULL,
  error_message VARCHAR(300) NULL,
  prompt_tokens INT NOT NULL DEFAULT 0,
  completion_tokens INT NOT NULL DEFAULT 0,
  duration_ms BIGINT NOT NULL DEFAULT 0,
  creator VARCHAR(64) NOT NULL,
  create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updater VARCHAR(64) NOT NULL,
  update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  deleted BIT(1) NOT NULL DEFAULT b'0',
  PRIMARY KEY (id),
  KEY idx_user_time (tenant_id,user_id,create_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS work_sim_device (
  id BIGINT NOT NULL AUTO_INCREMENT,
  tenant_id BIGINT NOT NULL,
  code VARCHAR(64) NOT NULL,
  name VARCHAR(100) NOT NULL,
  type VARCHAR(50) NOT NULL,
  region VARCHAR(40) NOT NULL,
  status VARCHAR(16) NOT NULL DEFAULT 'online',
  signal_dbm INT NOT NULL DEFAULT -70,
  traffic_mb DECIMAL(12,2) NOT NULL DEFAULT 0,
  traffic_limit_mb DECIMAL(12,2) NOT NULL DEFAULT 1500,
  temperature DECIMAL(6,2) NOT NULL DEFAULT 25,
  simulation_mode VARCHAR(16) NOT NULL DEFAULT 'auto',
  mode_until DATETIME NULL,
  simulation_enabled BIT(1) NOT NULL DEFAULT b'1',
  is_demo BIT(1) NOT NULL DEFAULT b'1',
  last_reported_at DATETIME NULL,
  creator VARCHAR(64) NOT NULL DEFAULT 'simulator',
  create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updater VARCHAR(64) NOT NULL DEFAULT 'simulator',
  update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  deleted BIT(1) NOT NULL DEFAULT b'0',
  PRIMARY KEY (id), UNIQUE KEY uk_device_code (tenant_id,code),
  KEY idx_status (tenant_id,deleted,status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS work_sim_telemetry (
  id BIGINT NOT NULL AUTO_INCREMENT,
  tenant_id BIGINT NOT NULL,
  device_id BIGINT NOT NULL,
  signal_dbm INT NOT NULL,
  traffic_mb DECIMAL(12,2) NOT NULL,
  temperature DECIMAL(6,2) NOT NULL,
  status VARCHAR(16) NOT NULL,
  reported_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY(id), KEY idx_device_time(tenant_id,device_id,reported_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS work_sim_alarm (
  id BIGINT NOT NULL AUTO_INCREMENT,
  tenant_id BIGINT NOT NULL,
  device_id BIGINT NOT NULL,
  kind VARCHAR(24) NOT NULL,
  level VARCHAR(16) NOT NULL,
  message VARCHAR(300) NOT NULL,
  status VARCHAR(20) NOT NULL DEFAULT 'active',
  active_key VARCHAR(100) GENERATED ALWAYS AS (CASE WHEN status <> 'resolved' THEN CONCAT(device_id,':',kind) ELSE NULL END) STORED,
  acknowledged_by BIGINT NULL,
  acknowledged_at DATETIME NULL,
  resolved_at DATETIME NULL,
  process_note VARCHAR(300) NULL,
  create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY(id), UNIQUE KEY uk_active_alarm(tenant_id,active_key),
  KEY idx_alarm_status(tenant_id,status,create_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS work_visit_request (
  id BIGINT NOT NULL AUTO_INCREMENT,
  tenant_id BIGINT NOT NULL,
  user_id BIGINT NOT NULL,
  request_key VARCHAR(80) NOT NULL,
  customer_id BIGINT NOT NULL,
  followup_id BIGINT NOT NULL,
  create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY(id), UNIQUE KEY uk_visit_request(tenant_id,user_id,request_key)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

INSERT INTO work_sim_device (id,tenant_id,code,name,type,region,traffic_limit_mb)
SELECT 20000+n,1,CONCAT('SIM-',LPAD(n,3,'0')),
CONCAT(ELT(1+MOD(n-1,4),'园区网关','环境传感器','视频终端','能耗采集器'),'-',LPAD(n,2,'0'),'（模拟）'),
ELT(1+MOD(n-1,4),'5G 网关','环境传感器','视频终端','智能电表'),
ELT(1+MOD(n-1,6),'华北','华东','华南','华中','西南','西北'),1500
FROM (SELECT 1 n UNION ALL SELECT 2 UNION ALL SELECT 3 UNION ALL SELECT 4 UNION ALL SELECT 5 UNION ALL SELECT 6
UNION ALL SELECT 7 UNION ALL SELECT 8 UNION ALL SELECT 9 UNION ALL SELECT 10 UNION ALL SELECT 11 UNION ALL SELECT 12
UNION ALL SELECT 13 UNION ALL SELECT 14 UNION ALL SELECT 15 UNION ALL SELECT 16 UNION ALL SELECT 17 UNION ALL SELECT 18
UNION ALL SELECT 19 UNION ALL SELECT 20 UNION ALL SELECT 21 UNION ALL SELECT 22 UNION ALL SELECT 23 UNION ALL SELECT 24) nums
ON DUPLICATE KEY UPDATE id=id;
