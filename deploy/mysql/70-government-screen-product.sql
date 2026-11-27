SET NAMES utf8mb4;
-- Independent government product; do not expand existing tenant packages or seed business data.
INSERT INTO system_menu (id,name,permission,type,sort,parent_id,path,icon,component,component_name,status,visible,keep_alive,always_show) VALUES (971010,'数字政府产品','screen:product:government-v1',3,9,971001,'','','','',0,b'1',b'1',b'1');

CREATE TABLE work_screen_gov_district (
  tenant_id BIGINT NOT NULL,
  product VARCHAR(40) NOT NULL,
  instance_id CHAR(36) NOT NULL,
  sort_order INT NOT NULL,
  record_id VARCHAR(60) NOT NULL,
  name VARCHAR(120) NOT NULL,
  case_count BIGINT NULL,
  growth_rate DOUBLE NULL,
  display_x DOUBLE NOT NULL,
  display_y DOUBLE NOT NULL,
  PRIMARY KEY (tenant_id,product,instance_id,record_id),
  KEY idx_gov_districts_order (tenant_id,product,instance_id,sort_order),
  CONSTRAINT fk_gov_districts_dataset FOREIGN KEY (tenant_id,product,instance_id)
    REFERENCES work_screen_dataset (tenant_id,product,instance_id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='独立数字政府大屏区县办件与点位';

CREATE TABLE work_screen_gov_service (
  tenant_id BIGINT NOT NULL,
  product VARCHAR(40) NOT NULL,
  instance_id CHAR(36) NOT NULL,
  sort_order INT NOT NULL,
  record_id VARCHAR(60) NOT NULL,
  name VARCHAR(120) NOT NULL,
  icon VARCHAR(120) NOT NULL,
  numeric_value DOUBLE NULL,
  unit VARCHAR(20) NOT NULL,
  share_rate DOUBLE NULL,
  category_label VARCHAR(120) NOT NULL,
  note VARCHAR(120) NOT NULL,
  PRIMARY KEY (tenant_id,product,instance_id,record_id),
  KEY idx_gov_services_order (tenant_id,product,instance_id,sort_order),
  CONSTRAINT fk_gov_services_dataset FOREIGN KEY (tenant_id,product,instance_id)
    REFERENCES work_screen_dataset (tenant_id,product,instance_id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='独立数字政府大屏民生服务';

CREATE TABLE work_screen_gov_operation (
  tenant_id BIGINT NOT NULL,
  product VARCHAR(40) NOT NULL,
  instance_id CHAR(36) NOT NULL,
  sort_order INT NOT NULL,
  record_id VARCHAR(60) NOT NULL,
  name VARCHAR(120) NOT NULL,
  group_code VARCHAR(120) NOT NULL,
  status VARCHAR(120) NOT NULL,
  numeric_value DOUBLE NULL,
  unit VARCHAR(20) NOT NULL,
  metric_label VARCHAR(120) NOT NULL,
  change_rate DOUBLE NULL,
  PRIMARY KEY (tenant_id,product,instance_id,record_id),
  KEY idx_gov_operations_order (tenant_id,product,instance_id,sort_order),
  CONSTRAINT fk_gov_operations_dataset FOREIGN KEY (tenant_id,product,instance_id)
    REFERENCES work_screen_dataset (tenant_id,product,instance_id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='独立数字政府大屏城市运行指标';

CREATE TABLE work_screen_gov_governance (
  tenant_id BIGINT NOT NULL,
  product VARCHAR(40) NOT NULL,
  instance_id CHAR(36) NOT NULL,
  sort_order INT NOT NULL,
  record_id VARCHAR(60) NOT NULL,
  name VARCHAR(120) NOT NULL,
  icon VARCHAR(120) NOT NULL,
  numeric_value DOUBLE NULL,
  unit VARCHAR(20) NOT NULL,
  trend_label VARCHAR(120) NOT NULL,
  change_rate DOUBLE NULL,
  status VARCHAR(120) NOT NULL,
  PRIMARY KEY (tenant_id,product,instance_id,record_id),
  KEY idx_gov_governance_order (tenant_id,product,instance_id,sort_order),
  CONSTRAINT fk_gov_governance_dataset FOREIGN KEY (tenant_id,product,instance_id)
    REFERENCES work_screen_dataset (tenant_id,product,instance_id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='独立数字政府大屏城市治理专题';

CREATE TABLE work_screen_gov_summary (
  tenant_id BIGINT NOT NULL,
  product VARCHAR(40) NOT NULL,
  instance_id CHAR(36) NOT NULL,
  sort_order INT NOT NULL,
  record_id VARCHAR(60) NOT NULL,
  name VARCHAR(120) NOT NULL,
  icon VARCHAR(120) NOT NULL,
  primary_label VARCHAR(120) NOT NULL,
  primary_value DOUBLE NULL,
  primary_unit VARCHAR(20) NOT NULL,
  status VARCHAR(120) NOT NULL,
  secondary_label VARCHAR(120) NOT NULL,
  secondary_value DOUBLE NULL,
  secondary_unit VARCHAR(20) NOT NULL,
  change_rate DOUBLE NULL,
  PRIMARY KEY (tenant_id,product,instance_id,record_id),
  KEY idx_gov_summaries_order (tenant_id,product,instance_id,sort_order),
  CONSTRAINT fk_gov_summaries_dataset FOREIGN KEY (tenant_id,product,instance_id)
    REFERENCES work_screen_dataset (tenant_id,product,instance_id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='独立数字政府大屏城市综合摘要';

CREATE TABLE work_screen_gov_landmark (
  tenant_id BIGINT NOT NULL,
  product VARCHAR(40) NOT NULL,
  instance_id CHAR(36) NOT NULL,
  sort_order INT NOT NULL,
  record_id VARCHAR(60) NOT NULL,
  name VARCHAR(120) NOT NULL,
  category VARCHAR(120) NOT NULL,
  display_x DOUBLE NOT NULL,
  display_y DOUBLE NOT NULL,
  numeric_value DOUBLE NULL,
  unit VARCHAR(20) NOT NULL,
  status VARCHAR(120) NOT NULL,
  PRIMARY KEY (tenant_id,product,instance_id,record_id),
  KEY idx_gov_landmarks_order (tenant_id,product,instance_id,sort_order),
  CONSTRAINT fk_gov_landmarks_dataset FOREIGN KEY (tenant_id,product,instance_id)
    REFERENCES work_screen_dataset (tenant_id,product,instance_id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='独立数字政府大屏城市专题点位';
