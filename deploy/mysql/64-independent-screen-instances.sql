SET NAMES utf8mb4;
-- 独立大屏业务快照；不引用 CRM、ERP、IoT、BPM 表。不初始化任何用户数据。
CREATE TABLE IF NOT EXISTS work_screen_instance (
  id CHAR(36) NOT NULL,
  tenant_id BIGINT NOT NULL,
  owner_user_id BIGINT NOT NULL,
  product VARCHAR(40) NOT NULL,
  name VARCHAR(120) NOT NULL,
  data_kind VARCHAR(20) NOT NULL,
  payload JSON NOT NULL,
  revision BIGINT NOT NULL DEFAULT 1,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  KEY idx_screen_owner (tenant_id, owner_user_id, product, updated_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='独立交付大屏实例；租户与实例所有者双重隔离';
