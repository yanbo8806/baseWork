SET NAMES utf8mb4;
-- Add independent products and typed safety records. Existing customer packages are not expanded.
INSERT INTO system_menu (id,name,permission,type,sort,parent_id,path,icon,component,component_name,status,visible,keep_alive,always_show) VALUES
 (971008,'消防安全监测产品','screen:product:fire-v1',3,7,971001,'','','','',0,b'1',b'1',b'1'),
 (971009,'地质灾害监测产品','screen:product:geology-v1',3,8,971001,'','','','',0,b'1',b'1',b'1');

ALTER TABLE work_screen_dataset
 ADD COLUMN location VARCHAR(120) NOT NULL DEFAULT '',
 ADD COLUMN weather VARCHAR(120) NOT NULL DEFAULT '';

CREATE TABLE work_screen_monitor_point (
  tenant_id BIGINT NOT NULL,
  product VARCHAR(40) NOT NULL,
  instance_id CHAR(36) NOT NULL,
  sort_order INT NOT NULL,
  record_id VARCHAR(60) NOT NULL,
  name VARCHAR(120) NOT NULL,
  category VARCHAR(120) NOT NULL,
  display_x DOUBLE NOT NULL,
  display_y DOUBLE NOT NULL,
  level BIGINT NOT NULL,
  status VARCHAR(120) NOT NULL,
  numeric_value DOUBLE NULL,
  unit VARCHAR(20) NOT NULL,
  PRIMARY KEY (tenant_id,product,instance_id,record_id),
  KEY idx_points_order (tenant_id,product,instance_id,sort_order),
  CONSTRAINT fk_screen_points_dataset FOREIGN KEY (tenant_id,product,instance_id)
    REFERENCES work_screen_dataset (tenant_id,product,instance_id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='独立大屏监测点与场所';

CREATE TABLE work_screen_device_group (
  tenant_id BIGINT NOT NULL,
  product VARCHAR(40) NOT NULL,
  instance_id CHAR(36) NOT NULL,
  sort_order INT NOT NULL,
  record_id VARCHAR(60) NOT NULL,
  name VARCHAR(60) NOT NULL,
  online_count BIGINT NOT NULL,
  total_count BIGINT NOT NULL,
  PRIMARY KEY (tenant_id,product,instance_id,record_id),
  KEY idx_devices_order (tenant_id,product,instance_id,sort_order),
  CONSTRAINT fk_screen_devices_dataset FOREIGN KEY (tenant_id,product,instance_id)
    REFERENCES work_screen_dataset (tenant_id,product,instance_id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='独立大屏设备在线统计';

CREATE TABLE work_screen_alert_event (
  tenant_id BIGINT NOT NULL,
  product VARCHAR(40) NOT NULL,
  instance_id CHAR(36) NOT NULL,
  sort_order INT NOT NULL,
  record_id VARCHAR(60) NOT NULL,
  point_id VARCHAR(60) NOT NULL,
  name VARCHAR(120) NOT NULL,
  occurred_at VARCHAR(50) NOT NULL,
  category VARCHAR(60) NOT NULL,
  level BIGINT NOT NULL,
  state VARCHAR(120) NOT NULL,
  progress DOUBLE NOT NULL,
  PRIMARY KEY (tenant_id,product,instance_id,record_id),
  KEY idx_events_order (tenant_id,product,instance_id,sort_order),
  CONSTRAINT fk_screen_events_dataset FOREIGN KEY (tenant_id,product,instance_id)
    REFERENCES work_screen_dataset (tenant_id,product,instance_id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='独立大屏预警与处置事件';

CREATE TABLE work_screen_response_resource (
  tenant_id BIGINT NOT NULL,
  product VARCHAR(40) NOT NULL,
  instance_id CHAR(36) NOT NULL,
  sort_order INT NOT NULL,
  record_id VARCHAR(60) NOT NULL,
  name VARCHAR(80) NOT NULL,
  kind VARCHAR(120) NOT NULL,
  resource_count BIGINT NOT NULL,
  status VARCHAR(60) NOT NULL,
  PRIMARY KEY (tenant_id,product,instance_id,record_id),
  KEY idx_resources_order (tenant_id,product,instance_id,sort_order),
  CONSTRAINT fk_screen_resources_dataset FOREIGN KEY (tenant_id,product,instance_id)
    REFERENCES work_screen_dataset (tenant_id,product,instance_id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='独立大屏重点场所与应急资源';

CREATE TABLE work_screen_observation (
  tenant_id BIGINT NOT NULL,
  product VARCHAR(40) NOT NULL,
  instance_id CHAR(36) NOT NULL,
  sort_order INT NOT NULL,
  record_id VARCHAR(60) NOT NULL,
  point_id VARCHAR(60) NOT NULL,
  name VARCHAR(60) NOT NULL,
  current_value DOUBLE NULL,
  unit VARCHAR(20) NOT NULL,
  threshold_value DOUBLE NULL,
  comparison_sign VARCHAR(120) NOT NULL,
  delta DOUBLE NULL,
  level BIGINT NOT NULL,
  PRIMARY KEY (tenant_id,product,instance_id,record_id),
  KEY idx_observations_order (tenant_id,product,instance_id,sort_order),
  CONSTRAINT fk_screen_observations_dataset FOREIGN KEY (tenant_id,product,instance_id)
    REFERENCES work_screen_dataset (tenant_id,product,instance_id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='独立大屏监测值与阈值';

CREATE TABLE work_screen_risk_assessment (
  tenant_id BIGINT NOT NULL,
  product VARCHAR(40) NOT NULL,
  instance_id CHAR(36) NOT NULL,
  sort_order INT NOT NULL,
  record_id VARCHAR(60) NOT NULL,
  label VARCHAR(80) NOT NULL,
  result_text VARCHAR(160) NOT NULL,
  level BIGINT NOT NULL,
  PRIMARY KEY (tenant_id,product,instance_id,record_id),
  KEY idx_assessments_order (tenant_id,product,instance_id,sort_order),
  CONSTRAINT fk_screen_assessments_dataset FOREIGN KEY (tenant_id,product,instance_id)
    REFERENCES work_screen_dataset (tenant_id,product,instance_id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='独立大屏研判结果';
