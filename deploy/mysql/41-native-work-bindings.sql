SET NAMES utf8mb4;
CREATE TABLE IF NOT EXISTS work_agent_tool_binding (
  tenant_id BIGINT NOT NULL,
  agent_id BIGINT NOT NULL,
  tool_name VARCHAR(64) NOT NULL,
  PRIMARY KEY (tenant_id,agent_id,tool_name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
