SET NAMES utf8mb4;
CREATE TABLE IF NOT EXISTS work_native_demo_device (
  tenant_id BIGINT NOT NULL,
  device_id BIGINT NOT NULL,
  PRIMARY KEY (tenant_id,device_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
