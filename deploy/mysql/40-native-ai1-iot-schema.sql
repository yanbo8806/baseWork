-- Independently authored from the MIT Java entity contracts at the pinned upstream commit.
-- No vendor SQL, commercial attachments or external seed dumps are used.
SET NAMES utf8mb4;

-- Entity: yudao-module-ai1-springai/src/main/java/cn/iocoder/yudao/module/ai1/dal/dataobject/agent/Ai1AgentDO.java
CREATE TABLE IF NOT EXISTS `ai1_agent` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(255) NULL,
  `introduction` LONGTEXT NULL,
  `provider_id` BIGINT NULL,
  `model_id` BIGINT NULL,
  `system_prompt` LONGTEXT NULL,
  `knowledge_base_ids` LONGTEXT NULL,
  `mcp_ids` LONGTEXT NULL,
  `skill_ids` LONGTEXT NULL,
  `memory_enabled` BIT(1) NOT NULL DEFAULT b'0',
  `status` INT NULL,
  `creator` VARCHAR(64) NOT NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NOT NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `idx_tenant_created` (`tenant_id`,`deleted`,`create_time`),
  KEY `idx_provider_id` (`tenant_id`,`provider_id`,`deleted`),
  KEY `idx_model_id` (`tenant_id`,`model_id`,`deleted`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Entity: yudao-module-ai1-springai/src/main/java/cn/iocoder/yudao/module/ai1/dal/dataobject/knowledge/Ai1KnowledgeBaseDO.java
CREATE TABLE IF NOT EXISTS `ai1_knowledge_base` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(255) NULL,
  `description` LONGTEXT NULL,
  `embedding_provider_id` BIGINT NULL,
  `embedding_model_id` BIGINT NULL,
  `chunk_size` INT NULL,
  `chunk_overlap` INT NULL,
  `top_k` INT NULL,
  `status` INT NULL,
  `creator` VARCHAR(64) NOT NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NOT NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `idx_tenant_created` (`tenant_id`,`deleted`,`create_time`),
  KEY `idx_embedding_provider_id` (`tenant_id`,`embedding_provider_id`,`deleted`),
  KEY `idx_embedding_model_id` (`tenant_id`,`embedding_model_id`,`deleted`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Entity: yudao-module-ai1-springai/src/main/java/cn/iocoder/yudao/module/ai1/dal/dataobject/knowledge/Ai1KnowledgeDocumentDO.java
CREATE TABLE IF NOT EXISTS `ai1_knowledge_document` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `knowledge_base_id` BIGINT NULL,
  `name` VARCHAR(255) NULL,
  `content` LONGTEXT NULL,
  `chunk_count` INT NULL,
  `status` INT NULL,
  `creator` VARCHAR(64) NOT NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NOT NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `idx_tenant_created` (`tenant_id`,`deleted`,`create_time`),
  KEY `idx_knowledge_base_id` (`tenant_id`,`knowledge_base_id`,`deleted`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Entity: yudao-module-ai1-springai/src/main/java/cn/iocoder/yudao/module/ai1/dal/dataobject/mcp/Ai1McpDO.java
CREATE TABLE IF NOT EXISTS `ai1_mcp` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(255) NULL,
  `transport` VARCHAR(255) NULL,
  `url` LONGTEXT NULL,
  `headers` LONGTEXT NULL,
  `config` LONGTEXT NULL,
  `status` INT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NOT NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NOT NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `idx_tenant_created` (`tenant_id`,`deleted`,`create_time`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Entity: yudao-module-ai1-springai/src/main/java/cn/iocoder/yudao/module/ai1/dal/dataobject/memory/Ai1MemoryDO.java
CREATE TABLE IF NOT EXISTS `ai1_memory` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `agent_id` BIGINT NULL,
  `user_id` BIGINT NULL,
  `content` LONGTEXT NULL,
  `last_message_id` BIGINT NULL,
  `creator` VARCHAR(64) NOT NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NOT NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `idx_tenant_created` (`tenant_id`,`deleted`,`create_time`),
  KEY `idx_agent_id` (`tenant_id`,`agent_id`,`deleted`),
  KEY `idx_user_id` (`tenant_id`,`user_id`,`deleted`),
  KEY `idx_last_message_id` (`tenant_id`,`last_message_id`,`deleted`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Entity: yudao-module-ai1-springai/src/main/java/cn/iocoder/yudao/module/ai1/dal/dataobject/model/Ai1ModelDO.java
CREATE TABLE IF NOT EXISTS `ai1_model` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `provider_id` BIGINT NULL,
  `name` VARCHAR(255) NULL,
  `model` VARCHAR(255) NULL,
  `type` INT NULL,
  `status` INT NULL,
  `creator` VARCHAR(64) NOT NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NOT NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `idx_tenant_created` (`tenant_id`,`deleted`,`create_time`),
  KEY `idx_provider_id` (`tenant_id`,`provider_id`,`deleted`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Entity: yudao-module-ai1-springai/src/main/java/cn/iocoder/yudao/module/ai1/dal/dataobject/model/Ai1ProviderDO.java
CREATE TABLE IF NOT EXISTS `ai1_provider` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(255) NULL,
  `base_url` LONGTEXT NULL,
  `api_key` LONGTEXT NULL,
  `headers` LONGTEXT NULL,
  `status` INT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NOT NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NOT NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `idx_tenant_created` (`tenant_id`,`deleted`,`create_time`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Entity: yudao-module-ai1-springai/src/main/java/cn/iocoder/yudao/module/ai1/dal/dataobject/session/Ai1SessionDO.java
CREATE TABLE IF NOT EXISTS `ai1_session` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `agent_id` BIGINT NULL,
  `user_id` BIGINT NULL,
  `title` VARCHAR(255) NULL,
  `creator` VARCHAR(64) NOT NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NOT NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `idx_tenant_created` (`tenant_id`,`deleted`,`create_time`),
  KEY `idx_agent_id` (`tenant_id`,`agent_id`,`deleted`),
  KEY `idx_user_id` (`tenant_id`,`user_id`,`deleted`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Entity: yudao-module-ai1-springai/src/main/java/cn/iocoder/yudao/module/ai1/dal/dataobject/session/Ai1SessionMessageDO.java
CREATE TABLE IF NOT EXISTS `ai1_session_message` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `session_id` BIGINT NULL,
  `role` VARCHAR(255) NULL,
  `reasoning` LONGTEXT NULL,
  `content` LONGTEXT NULL,
  `status` INT NULL,
  `creator` VARCHAR(64) NOT NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NOT NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `idx_tenant_created` (`tenant_id`,`deleted`,`create_time`),
  KEY `idx_session_id` (`tenant_id`,`session_id`,`deleted`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Entity: yudao-module-ai1-springai/src/main/java/cn/iocoder/yudao/module/ai1/dal/dataobject/skill/Ai1SkillDO.java
CREATE TABLE IF NOT EXISTS `ai1_skill` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(255) NULL,
  `description` LONGTEXT NULL,
  `version` VARCHAR(255) NULL,
  `status` INT NULL,
  `creator` VARCHAR(64) NOT NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NOT NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `idx_tenant_created` (`tenant_id`,`deleted`,`create_time`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Entity: yudao-module-ai1-springai/src/main/java/cn/iocoder/yudao/module/ai1/dal/dataobject/skill/Ai1SkillFileDO.java
CREATE TABLE IF NOT EXISTS `ai1_skill_file` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `skill_id` BIGINT NULL,
  `parent_id` BIGINT NULL,
  `name` VARCHAR(255) NULL,
  `type` INT NULL,
  `file_type` LONGTEXT NULL,
  `content` LONGTEXT NULL,
  `locked` BIT(1) NOT NULL DEFAULT b'0',
  `sort` INT NULL,
  `creator` VARCHAR(64) NOT NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NOT NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `idx_tenant_created` (`tenant_id`,`deleted`,`create_time`),
  KEY `idx_skill_id` (`tenant_id`,`skill_id`,`deleted`),
  KEY `idx_parent_id` (`tenant_id`,`parent_id`,`deleted`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Entity: yudao-module-iot/yudao-module-iot-biz/src/main/java/cn/iocoder/yudao/module/iot/dal/dataobject/alert/IotAlertConfigDO.java
CREATE TABLE IF NOT EXISTS `iot_alert_config` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(255) NULL,
  `description` LONGTEXT NULL,
  `level` INT NULL,
  `status` INT NULL,
  `scene_rule_ids` LONGTEXT NULL,
  `receive_user_ids` LONGTEXT NULL,
  `receive_types` LONGTEXT NULL,
  `sms_template_code` LONGTEXT NULL,
  `mail_template_code` LONGTEXT NULL,
  `notify_template_code` LONGTEXT NULL,
  `creator` VARCHAR(64) NOT NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NOT NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `idx_tenant_created` (`tenant_id`,`deleted`,`create_time`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Entity: yudao-module-iot/yudao-module-iot-biz/src/main/java/cn/iocoder/yudao/module/iot/dal/dataobject/alert/IotAlertRecordDO.java
CREATE TABLE IF NOT EXISTS `iot_alert_record` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `config_id` BIGINT NULL,
  `config_name` LONGTEXT NULL,
  `config_level` INT NULL,
  `scene_rule_id` BIGINT NULL,
  `product_id` BIGINT NULL,
  `device_id` BIGINT NULL,
  `device_message` LONGTEXT NULL,
  `process_status` BIT(1) NOT NULL DEFAULT b'0',
  `process_remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NOT NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NOT NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `idx_tenant_created` (`tenant_id`,`deleted`,`create_time`),
  KEY `idx_config_id` (`tenant_id`,`config_id`,`deleted`),
  KEY `idx_scene_rule_id` (`tenant_id`,`scene_rule_id`,`deleted`),
  KEY `idx_product_id` (`tenant_id`,`product_id`,`deleted`),
  KEY `idx_device_id` (`tenant_id`,`device_id`,`deleted`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Entity: yudao-module-iot/yudao-module-iot-biz/src/main/java/cn/iocoder/yudao/module/iot/dal/dataobject/device/IotDeviceDO.java
CREATE TABLE IF NOT EXISTS `iot_device` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `device_name` VARCHAR(255) NULL,
  `nickname` LONGTEXT NULL,
  `serial_number` VARCHAR(255) NULL,
  `pic_url` LONGTEXT NULL,
  `group_ids` LONGTEXT NULL,
  `product_id` BIGINT NULL,
  `product_key` VARCHAR(255) NULL,
  `device_type` INT NULL,
  `gateway_id` BIGINT NULL,
  `state` INT NULL,
  `online_time` DATETIME(3) NULL,
  `offline_time` DATETIME(3) NULL,
  `active_time` DATETIME(3) NULL,
  `firmware_id` BIGINT NULL,
  `device_secret` VARCHAR(255) NULL,
  `latitude` DECIMAL(24,6) NULL,
  `longitude` DECIMAL(24,6) NULL,
  `config` LONGTEXT NULL,
  `creator` VARCHAR(64) NOT NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NOT NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `idx_tenant_created` (`tenant_id`,`deleted`,`create_time`),
  KEY `idx_product_id` (`tenant_id`,`product_id`,`deleted`),
  KEY `idx_gateway_id` (`tenant_id`,`gateway_id`,`deleted`),
  KEY `idx_firmware_id` (`tenant_id`,`firmware_id`,`deleted`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Entity: yudao-module-iot/yudao-module-iot-biz/src/main/java/cn/iocoder/yudao/module/iot/dal/dataobject/device/IotDeviceGroupDO.java
CREATE TABLE IF NOT EXISTS `iot_device_group` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(255) NULL,
  `status` INT NULL,
  `description` LONGTEXT NULL,
  `creator` VARCHAR(64) NOT NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NOT NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `idx_tenant_created` (`tenant_id`,`deleted`,`create_time`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Entity: yudao-module-iot/yudao-module-iot-biz/src/main/java/cn/iocoder/yudao/module/iot/dal/dataobject/device/IotDeviceModbusConfigDO.java
CREATE TABLE IF NOT EXISTS `iot_device_modbus_config` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `product_id` BIGINT NULL,
  `device_id` BIGINT NULL,
  `ip` LONGTEXT NULL,
  `port` INT NULL,
  `slave_id` INT NULL,
  `timeout` INT NULL,
  `retry_interval` INT NULL,
  `mode` INT NULL,
  `frame_format` INT NULL,
  `status` INT NULL,
  `creator` VARCHAR(64) NOT NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NOT NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `idx_tenant_created` (`tenant_id`,`deleted`,`create_time`),
  KEY `idx_product_id` (`tenant_id`,`product_id`,`deleted`),
  KEY `idx_device_id` (`tenant_id`,`device_id`,`deleted`),
  KEY `idx_slave_id` (`tenant_id`,`slave_id`,`deleted`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Entity: yudao-module-iot/yudao-module-iot-biz/src/main/java/cn/iocoder/yudao/module/iot/dal/dataobject/device/IotDeviceModbusPointDO.java
CREATE TABLE IF NOT EXISTS `iot_device_modbus_point` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `device_id` BIGINT NULL,
  `thing_model_id` BIGINT NULL,
  `identifier` VARCHAR(255) NULL,
  `name` VARCHAR(255) NULL,
  `function_code` INT NULL,
  `register_address` INT NULL,
  `register_count` INT NULL,
  `byte_order` LONGTEXT NULL,
  `raw_data_type` LONGTEXT NULL,
  `scale` DECIMAL(24,6) NULL,
  `poll_interval` INT NULL,
  `status` INT NULL,
  `creator` VARCHAR(64) NOT NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NOT NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `idx_tenant_created` (`tenant_id`,`deleted`,`create_time`),
  KEY `idx_device_id` (`tenant_id`,`device_id`,`deleted`),
  KEY `idx_thing_model_id` (`tenant_id`,`thing_model_id`,`deleted`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Entity: yudao-module-iot/yudao-module-iot-biz/src/main/java/cn/iocoder/yudao/module/iot/dal/dataobject/device/IotDeviceShadowDO.java
CREATE TABLE IF NOT EXISTS `iot_device_shadow` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `device_id` BIGINT NULL,
  `product_id` BIGINT NULL,
  `product_key` VARCHAR(255) NULL,
  `device_name` VARCHAR(255) NULL,
  `reported` LONGTEXT NULL,
  `desired` LONGTEXT NULL,
  `metadata` LONGTEXT NULL,
  `version` BIGINT NULL,
  `shadow_time` BIGINT NULL,
  `status` INT NULL,
  `creator` VARCHAR(64) NOT NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NOT NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `idx_tenant_created` (`tenant_id`,`deleted`,`create_time`),
  KEY `idx_device_id` (`tenant_id`,`device_id`,`deleted`),
  KEY `idx_product_id` (`tenant_id`,`product_id`,`deleted`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Entity: yudao-module-iot/yudao-module-iot-biz/src/main/java/cn/iocoder/yudao/module/iot/dal/dataobject/ota/IotOtaFirmwareDO.java
CREATE TABLE IF NOT EXISTS `iot_ota_firmware` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(255) NULL,
  `description` LONGTEXT NULL,
  `version` VARCHAR(255) NULL,
  `product_id` BIGINT NULL,
  `file_url` LONGTEXT NULL,
  `file_size` BIGINT NULL,
  `file_digest_algorithm` LONGTEXT NULL,
  `file_digest_value` LONGTEXT NULL,
  `creator` VARCHAR(64) NOT NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NOT NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `idx_tenant_created` (`tenant_id`,`deleted`,`create_time`),
  KEY `idx_product_id` (`tenant_id`,`product_id`,`deleted`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Entity: yudao-module-iot/yudao-module-iot-biz/src/main/java/cn/iocoder/yudao/module/iot/dal/dataobject/ota/IotOtaTaskDO.java
CREATE TABLE IF NOT EXISTS `iot_ota_task` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(255) NULL,
  `description` LONGTEXT NULL,
  `firmware_id` BIGINT NULL,
  `status` INT NULL,
  `device_scope` INT NULL,
  `device_total_count` INT NULL,
  `device_success_count` INT NULL,
  `creator` VARCHAR(64) NOT NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NOT NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `idx_tenant_created` (`tenant_id`,`deleted`,`create_time`),
  KEY `idx_firmware_id` (`tenant_id`,`firmware_id`,`deleted`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Entity: yudao-module-iot/yudao-module-iot-biz/src/main/java/cn/iocoder/yudao/module/iot/dal/dataobject/ota/IotOtaTaskRecordDO.java
CREATE TABLE IF NOT EXISTS `iot_ota_task_record` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `firmware_id` BIGINT NULL,
  `task_id` BIGINT NULL,
  `device_id` BIGINT NULL,
  `from_firmware_id` BIGINT NULL,
  `status` INT NULL,
  `progress` INT NULL,
  `description` LONGTEXT NULL,
  `creator` VARCHAR(64) NOT NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NOT NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `idx_tenant_created` (`tenant_id`,`deleted`,`create_time`),
  KEY `idx_firmware_id` (`tenant_id`,`firmware_id`,`deleted`),
  KEY `idx_task_id` (`tenant_id`,`task_id`,`deleted`),
  KEY `idx_device_id` (`tenant_id`,`device_id`,`deleted`),
  KEY `idx_from_firmware_id` (`tenant_id`,`from_firmware_id`,`deleted`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Entity: yudao-module-iot/yudao-module-iot-biz/src/main/java/cn/iocoder/yudao/module/iot/dal/dataobject/product/IotProductCategoryDO.java
CREATE TABLE IF NOT EXISTS `iot_product_category` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(255) NULL,
  `sort` INT NULL,
  `status` INT NULL,
  `description` LONGTEXT NULL,
  `creator` VARCHAR(64) NOT NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NOT NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `idx_tenant_created` (`tenant_id`,`deleted`,`create_time`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Entity: yudao-module-iot/yudao-module-iot-biz/src/main/java/cn/iocoder/yudao/module/iot/dal/dataobject/product/IotProductDO.java
CREATE TABLE IF NOT EXISTS `iot_product` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(255) NULL,
  `product_key` VARCHAR(255) NULL,
  `product_secret` LONGTEXT NULL,
  `register_enabled` BIT(1) NOT NULL DEFAULT b'0',
  `category_id` BIGINT NULL,
  `icon` LONGTEXT NULL,
  `pic_url` LONGTEXT NULL,
  `description` LONGTEXT NULL,
  `status` INT NULL,
  `device_type` INT NULL,
  `net_type` INT NULL,
  `protocol_type` LONGTEXT NULL,
  `serialize_type` LONGTEXT NULL,
  `script_content` LONGTEXT NULL,
  `script_enabled` BIT(1) NOT NULL DEFAULT b'0',
  `creator` VARCHAR(64) NOT NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NOT NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `idx_tenant_created` (`tenant_id`,`deleted`,`create_time`),
  KEY `idx_category_id` (`tenant_id`,`category_id`,`deleted`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Entity: yudao-module-iot/yudao-module-iot-biz/src/main/java/cn/iocoder/yudao/module/iot/dal/dataobject/rule/IotDataRuleDO.java
CREATE TABLE IF NOT EXISTS `iot_data_rule` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(255) NULL,
  `description` LONGTEXT NULL,
  `status` INT NULL,
  `source_configs` LONGTEXT NULL,
  `sink_ids` LONGTEXT NULL,
  `creator` VARCHAR(64) NOT NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NOT NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `idx_tenant_created` (`tenant_id`,`deleted`,`create_time`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Entity: yudao-module-iot/yudao-module-iot-biz/src/main/java/cn/iocoder/yudao/module/iot/dal/dataobject/rule/IotDataSinkDO.java
CREATE TABLE IF NOT EXISTS `iot_data_sink` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(255) NULL,
  `description` LONGTEXT NULL,
  `status` INT NULL,
  `type` INT NULL,
  `config` LONGTEXT NULL,
  `creator` VARCHAR(64) NOT NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NOT NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `idx_tenant_created` (`tenant_id`,`deleted`,`create_time`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Entity: yudao-module-iot/yudao-module-iot-biz/src/main/java/cn/iocoder/yudao/module/iot/dal/dataobject/rule/IotSceneRuleDO.java
CREATE TABLE IF NOT EXISTS `iot_scene_rule` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(255) NULL,
  `description` LONGTEXT NULL,
  `status` INT NULL,
  `last_trigger_time` DATETIME(3) NULL,
  `triggers` LONGTEXT NULL,
  `actions` LONGTEXT NULL,
  `creator` VARCHAR(64) NOT NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NOT NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `idx_tenant_created` (`tenant_id`,`deleted`,`create_time`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Entity: yudao-module-iot/yudao-module-iot-biz/src/main/java/cn/iocoder/yudao/module/iot/dal/dataobject/thingmodel/IotThingModelDO.java
CREATE TABLE IF NOT EXISTS `iot_thing_model` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `identifier` VARCHAR(255) NULL,
  `name` VARCHAR(255) NULL,
  `description` LONGTEXT NULL,
  `product_id` BIGINT NULL,
  `product_key` VARCHAR(255) NULL,
  `type` INT NULL,
  `property` LONGTEXT NULL,
  `event` LONGTEXT NULL,
  `service` LONGTEXT NULL,
  `creator` VARCHAR(64) NOT NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NOT NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `idx_tenant_created` (`tenant_id`,`deleted`,`create_time`),
  KEY `idx_product_id` (`tenant_id`,`product_id`,`deleted`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
