SET NAMES utf8mb4;
CREATE TABLE IF NOT EXISTS work_video_camera (
  tenant_id BIGINT NOT NULL,
  camera_key VARCHAR(80) NOT NULL,
  device_id BIGINT NOT NULL,
  label VARCHAR(120) NOT NULL,
  PRIMARY KEY (tenant_id,camera_key)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE TABLE IF NOT EXISTS work_video_event (
  tenant_id BIGINT NOT NULL,
  camera_key VARCHAR(80) NOT NULL,
  event_id VARCHAR(120) NOT NULL,
  device_id BIGINT NOT NULL,
  source_time DOUBLE NOT NULL,
  delivered BIT(1) NOT NULL DEFAULT b'0',
  create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (tenant_id,camera_key,event_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
