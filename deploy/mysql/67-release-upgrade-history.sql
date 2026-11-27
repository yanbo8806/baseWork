SET NAMES utf8mb4;
-- Shared schema; customer installation tooling records successful immutable releases.
CREATE TABLE IF NOT EXISTS work_release_history (
  version VARCHAR(80) NOT NULL,
  manifest_sha256 CHAR(64) NOT NULL,
  installed_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (version)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='已成功启动的交付版本与发布清单校验';
