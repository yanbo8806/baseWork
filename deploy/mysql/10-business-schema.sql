-- Work工作台：自主编写的业务表结构。仅依据公开 MIT 源码的实体和查询契约。
-- Sources: ruoyi-vue-pro master-jdk17 da0d2a6ca2b83f7b60fe1943845fa5ea266cddd3
-- CREATE IF NOT EXISTS is deliberately non-destructive. Schema upgrades use new migrations.
SET NAMES utf8mb4;

-- Entity: yudao-module-crm/src/main/java/cn/iocoder/yudao/module/crm/dal/dataobject/business/CrmBusinessDO.java
CREATE TABLE IF NOT EXISTS `crm_business` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(255) NULL,
  `customer_id` BIGINT NULL,
  `follow_up_status` BIT(1) NOT NULL DEFAULT b'0',
  `contact_last_time` DATETIME NULL,
  `contact_next_time` DATETIME NULL,
  `owner_user_id` BIGINT NULL,
  `status_type_id` BIGINT NULL,
  `status_id` BIGINT NULL,
  `end_status` INT NULL,
  `end_remark` LONGTEXT NULL,
  `deal_time` DATETIME NULL,
  `total_product_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `discount_percent` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `total_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NOT NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NOT NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `idx_tenant_created` (`tenant_id`, `deleted`, `create_time`),
  KEY `idx_customer_id` (`tenant_id`, `customer_id`, `deleted`),
  KEY `idx_owner_user_id` (`tenant_id`, `owner_user_id`, `deleted`),
  KEY `idx_status_type_id` (`tenant_id`, `status_type_id`, `deleted`),
  KEY `idx_status_id` (`tenant_id`, `status_id`, `deleted`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='Work crm';

-- Entity: yudao-module-crm/src/main/java/cn/iocoder/yudao/module/crm/dal/dataobject/business/CrmBusinessProductDO.java
CREATE TABLE IF NOT EXISTS `crm_business_product` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `business_id` BIGINT NULL,
  `product_id` BIGINT NULL,
  `product_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `business_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `count` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `total_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `creator` VARCHAR(64) NOT NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NOT NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `idx_tenant_created` (`tenant_id`, `deleted`, `create_time`),
  KEY `idx_business_id` (`tenant_id`, `business_id`, `deleted`),
  KEY `idx_product_id` (`tenant_id`, `product_id`, `deleted`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='Work crm';

-- Entity: yudao-module-crm/src/main/java/cn/iocoder/yudao/module/crm/dal/dataobject/business/CrmBusinessStatusDO.java
CREATE TABLE IF NOT EXISTS `crm_business_status` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `type_id` BIGINT NULL,
  `name` VARCHAR(255) NULL,
  `percent` INT NOT NULL DEFAULT 0,
  `sort` INT NOT NULL DEFAULT 0,
  `creator` VARCHAR(64) NOT NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NOT NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `idx_tenant_created` (`tenant_id`, `deleted`, `create_time`),
  KEY `idx_type_id` (`tenant_id`, `type_id`, `deleted`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='Work crm';

-- Entity: yudao-module-crm/src/main/java/cn/iocoder/yudao/module/crm/dal/dataobject/business/CrmBusinessStatusTypeDO.java
CREATE TABLE IF NOT EXISTS `crm_business_status_type` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(255) NULL,
  `dept_ids` LONGTEXT NULL,
  `creator` VARCHAR(64) NOT NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NOT NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `idx_tenant_created` (`tenant_id`, `deleted`, `create_time`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='Work crm';

-- Entity: yudao-module-crm/src/main/java/cn/iocoder/yudao/module/crm/dal/dataobject/clue/CrmClueDO.java
CREATE TABLE IF NOT EXISTS `crm_clue` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(255) NULL,
  `follow_up_status` BIT(1) NOT NULL DEFAULT b'0',
  `contact_last_time` DATETIME NULL,
  `contact_last_content` LONGTEXT NULL,
  `contact_next_time` DATETIME NULL,
  `owner_user_id` BIGINT NULL,
  `transform_status` BIT(1) NOT NULL DEFAULT b'0',
  `customer_id` BIGINT NULL,
  `mobile` VARCHAR(255) NULL,
  `telephone` VARCHAR(255) NULL,
  `qq` VARCHAR(255) NULL,
  `wechat` VARCHAR(255) NULL,
  `email` VARCHAR(255) NULL,
  `area_id` INT NOT NULL DEFAULT 0,
  `detail_address` VARCHAR(255) NULL,
  `industry_id` INT NOT NULL DEFAULT 0,
  `level` INT NOT NULL DEFAULT 0,
  `source` INT NOT NULL DEFAULT 0,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NOT NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NOT NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `idx_tenant_created` (`tenant_id`, `deleted`, `create_time`),
  KEY `idx_owner_user_id` (`tenant_id`, `owner_user_id`, `deleted`),
  KEY `idx_customer_id` (`tenant_id`, `customer_id`, `deleted`),
  KEY `idx_area_id` (`tenant_id`, `area_id`, `deleted`),
  KEY `idx_industry_id` (`tenant_id`, `industry_id`, `deleted`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='Work crm';

-- Entity: yudao-module-crm/src/main/java/cn/iocoder/yudao/module/crm/dal/dataobject/contact/CrmContactBusinessDO.java
CREATE TABLE IF NOT EXISTS `crm_contact_business` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `contact_id` BIGINT NULL,
  `business_id` BIGINT NULL,
  `creator` VARCHAR(64) NOT NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NOT NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `idx_tenant_created` (`tenant_id`, `deleted`, `create_time`),
  KEY `idx_contact_id` (`tenant_id`, `contact_id`, `deleted`),
  KEY `idx_business_id` (`tenant_id`, `business_id`, `deleted`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='Work crm';

-- Entity: yudao-module-crm/src/main/java/cn/iocoder/yudao/module/crm/dal/dataobject/contact/CrmContactDO.java
CREATE TABLE IF NOT EXISTS `crm_contact` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(255) NULL,
  `customer_id` BIGINT NULL,
  `contact_last_time` DATETIME NULL,
  `contact_last_content` LONGTEXT NULL,
  `contact_next_time` DATETIME NULL,
  `owner_user_id` BIGINT NULL,
  `mobile` VARCHAR(255) NULL,
  `telephone` VARCHAR(255) NULL,
  `email` VARCHAR(255) NULL,
  `qq` BIGINT NULL,
  `wechat` VARCHAR(255) NULL,
  `area_id` INT NOT NULL DEFAULT 0,
  `detail_address` VARCHAR(255) NULL,
  `sex` INT NOT NULL DEFAULT 0,
  `master` BIT(1) NOT NULL DEFAULT b'0',
  `post` VARCHAR(255) NULL,
  `parent_id` BIGINT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NOT NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NOT NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `idx_tenant_created` (`tenant_id`, `deleted`, `create_time`),
  KEY `idx_customer_id` (`tenant_id`, `customer_id`, `deleted`),
  KEY `idx_owner_user_id` (`tenant_id`, `owner_user_id`, `deleted`),
  KEY `idx_area_id` (`tenant_id`, `area_id`, `deleted`),
  KEY `idx_parent_id` (`tenant_id`, `parent_id`, `deleted`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='Work crm';

-- Entity: yudao-module-crm/src/main/java/cn/iocoder/yudao/module/crm/dal/dataobject/contract/CrmContractConfigDO.java
CREATE TABLE IF NOT EXISTS `crm_contract_config` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `notify_enabled` BIT(1) NOT NULL DEFAULT b'0',
  `notify_days` INT NOT NULL DEFAULT 0,
  `creator` VARCHAR(64) NOT NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NOT NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `idx_tenant_created` (`tenant_id`, `deleted`, `create_time`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='Work crm';

-- Entity: yudao-module-crm/src/main/java/cn/iocoder/yudao/module/crm/dal/dataobject/contract/CrmContractDO.java
CREATE TABLE IF NOT EXISTS `crm_contract` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(255) NULL,
  `no` VARCHAR(255) NULL,
  `customer_id` BIGINT NULL,
  `business_id` BIGINT NULL,
  `contact_last_time` DATETIME NULL,
  `owner_user_id` BIGINT NULL,
  `process_instance_id` VARCHAR(255) NULL,
  `audit_status` INT NOT NULL DEFAULT 0,
  `order_date` DATETIME NULL,
  `start_time` DATETIME NULL,
  `end_time` DATETIME NULL,
  `total_product_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `discount_percent` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `total_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `sign_contact_id` BIGINT NULL,
  `sign_user_id` BIGINT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NOT NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NOT NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `idx_tenant_created` (`tenant_id`, `deleted`, `create_time`),
  KEY `idx_customer_id` (`tenant_id`, `customer_id`, `deleted`),
  KEY `idx_business_id` (`tenant_id`, `business_id`, `deleted`),
  KEY `idx_owner_user_id` (`tenant_id`, `owner_user_id`, `deleted`),
  KEY `idx_process_instance_id` (`tenant_id`, `process_instance_id`, `deleted`),
  KEY `idx_sign_contact_id` (`tenant_id`, `sign_contact_id`, `deleted`),
  KEY `idx_sign_user_id` (`tenant_id`, `sign_user_id`, `deleted`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='Work crm';

-- Entity: yudao-module-crm/src/main/java/cn/iocoder/yudao/module/crm/dal/dataobject/contract/CrmContractProductDO.java
CREATE TABLE IF NOT EXISTS `crm_contract_product` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `contract_id` BIGINT NULL,
  `product_id` BIGINT NULL,
  `product_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `contract_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `count` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `total_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `creator` VARCHAR(64) NOT NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NOT NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `idx_tenant_created` (`tenant_id`, `deleted`, `create_time`),
  KEY `idx_contract_id` (`tenant_id`, `contract_id`, `deleted`),
  KEY `idx_product_id` (`tenant_id`, `product_id`, `deleted`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='Work crm';

-- Entity: yudao-module-crm/src/main/java/cn/iocoder/yudao/module/crm/dal/dataobject/customer/CrmCustomerDO.java
CREATE TABLE IF NOT EXISTS `crm_customer` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(255) NULL,
  `follow_up_status` BIT(1) NOT NULL DEFAULT b'0',
  `contact_last_time` DATETIME NULL,
  `contact_last_content` LONGTEXT NULL,
  `contact_next_time` DATETIME NULL,
  `owner_user_id` BIGINT NULL,
  `owner_time` DATETIME NULL,
  `lock_status` BIT(1) NOT NULL DEFAULT b'0',
  `deal_status` BIT(1) NOT NULL DEFAULT b'0',
  `mobile` VARCHAR(255) NULL,
  `telephone` VARCHAR(255) NULL,
  `qq` VARCHAR(255) NULL,
  `wechat` VARCHAR(255) NULL,
  `email` VARCHAR(255) NULL,
  `area_id` INT NOT NULL DEFAULT 0,
  `detail_address` VARCHAR(255) NULL,
  `industry_id` INT NOT NULL DEFAULT 0,
  `level` INT NOT NULL DEFAULT 0,
  `source` INT NOT NULL DEFAULT 0,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NOT NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NOT NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `idx_tenant_created` (`tenant_id`, `deleted`, `create_time`),
  KEY `idx_owner_user_id` (`tenant_id`, `owner_user_id`, `deleted`),
  KEY `idx_area_id` (`tenant_id`, `area_id`, `deleted`),
  KEY `idx_industry_id` (`tenant_id`, `industry_id`, `deleted`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='Work crm';

-- Entity: yudao-module-crm/src/main/java/cn/iocoder/yudao/module/crm/dal/dataobject/customer/CrmCustomerLimitConfigDO.java
CREATE TABLE IF NOT EXISTS `crm_customer_limit_config` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `type` INT NOT NULL DEFAULT 0,
  `user_ids` LONGTEXT NULL,
  `dept_ids` LONGTEXT NULL,
  `max_count` INT NOT NULL DEFAULT 0,
  `deal_count_enabled` BIT(1) NOT NULL DEFAULT b'0',
  `creator` VARCHAR(64) NOT NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NOT NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `idx_tenant_created` (`tenant_id`, `deleted`, `create_time`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='Work crm';

-- Entity: yudao-module-crm/src/main/java/cn/iocoder/yudao/module/crm/dal/dataobject/customer/CrmCustomerPoolConfigDO.java
CREATE TABLE IF NOT EXISTS `crm_customer_pool_config` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `enabled` BIT(1) NOT NULL DEFAULT b'0',
  `contact_expire_days` INT NOT NULL DEFAULT 0,
  `deal_expire_days` INT NOT NULL DEFAULT 0,
  `notify_enabled` BIT(1) NOT NULL DEFAULT b'0',
  `notify_days` INT NOT NULL DEFAULT 0,
  `creator` VARCHAR(64) NOT NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NOT NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `idx_tenant_created` (`tenant_id`, `deleted`, `create_time`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='Work crm';

-- Entity: yudao-module-crm/src/main/java/cn/iocoder/yudao/module/crm/dal/dataobject/followup/CrmFollowUpRecordDO.java
CREATE TABLE IF NOT EXISTS `crm_follow_up_record` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `biz_type` INT NOT NULL DEFAULT 0,
  `biz_id` BIGINT NULL,
  `type` INT NOT NULL DEFAULT 0,
  `content` LONGTEXT NULL,
  `next_time` DATETIME NULL,
  `pic_urls` LONGTEXT NULL,
  `file_urls` LONGTEXT NULL,
  `business_ids` LONGTEXT NULL,
  `contact_ids` LONGTEXT NULL,
  `creator` VARCHAR(64) NOT NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NOT NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `idx_tenant_created` (`tenant_id`, `deleted`, `create_time`),
  KEY `idx_biz_id` (`tenant_id`, `biz_id`, `deleted`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='Work crm';

-- Entity: yudao-module-crm/src/main/java/cn/iocoder/yudao/module/crm/dal/dataobject/performance/CrmPerformanceConfigDO.java
CREATE TABLE IF NOT EXISTS `crm_performance_config` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `biz_type` INT NOT NULL DEFAULT 0,
  `object_id` BIGINT NULL,
  `object_type` INT NOT NULL DEFAULT 0,
  `year` INT NOT NULL DEFAULT 0,
  `year_target_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `january_target_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `february_target_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `march_target_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `april_target_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `may_target_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `june_target_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `july_target_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `august_target_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `september_target_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `october_target_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `november_target_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `december_target_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `creator` VARCHAR(64) NOT NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NOT NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `idx_tenant_created` (`tenant_id`, `deleted`, `create_time`),
  KEY `idx_object_id` (`tenant_id`, `object_id`, `deleted`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='Work crm';

-- Entity: yudao-module-crm/src/main/java/cn/iocoder/yudao/module/crm/dal/dataobject/permission/CrmOwnerRecordDO.java
CREATE TABLE IF NOT EXISTS `crm_owner_record` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `biz_type` INT NOT NULL DEFAULT 0,
  `biz_id` BIGINT NULL,
  `pre_owner_user_id` BIGINT NULL,
  `post_owner_user_id` BIGINT NULL,
  `creator` VARCHAR(64) NOT NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NOT NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `idx_tenant_created` (`tenant_id`, `deleted`, `create_time`),
  KEY `idx_biz_id` (`tenant_id`, `biz_id`, `deleted`),
  KEY `idx_pre_owner_user_id` (`tenant_id`, `pre_owner_user_id`, `deleted`),
  KEY `idx_post_owner_user_id` (`tenant_id`, `post_owner_user_id`, `deleted`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='Work crm';

-- Entity: yudao-module-crm/src/main/java/cn/iocoder/yudao/module/crm/dal/dataobject/permission/CrmPermissionDO.java
CREATE TABLE IF NOT EXISTS `crm_permission` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `biz_type` INT NOT NULL DEFAULT 0,
  `biz_id` BIGINT NULL,
  `user_id` BIGINT NULL,
  `level` INT NOT NULL DEFAULT 0,
  `creator` VARCHAR(64) NOT NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NOT NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `idx_tenant_created` (`tenant_id`, `deleted`, `create_time`),
  KEY `idx_biz_id` (`tenant_id`, `biz_id`, `deleted`),
  KEY `idx_user_id` (`tenant_id`, `user_id`, `deleted`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='Work crm';

-- Entity: yudao-module-crm/src/main/java/cn/iocoder/yudao/module/crm/dal/dataobject/product/CrmProductCategoryDO.java
CREATE TABLE IF NOT EXISTS `crm_product_category` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(255) NULL,
  `parent_id` BIGINT NULL,
  `creator` VARCHAR(64) NOT NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NOT NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `idx_tenant_created` (`tenant_id`, `deleted`, `create_time`),
  KEY `idx_parent_id` (`tenant_id`, `parent_id`, `deleted`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='Work crm';

-- Entity: yudao-module-crm/src/main/java/cn/iocoder/yudao/module/crm/dal/dataobject/product/CrmProductDO.java
CREATE TABLE IF NOT EXISTS `crm_product` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(255) NULL,
  `no` VARCHAR(255) NULL,
  `unit` INT NOT NULL DEFAULT 0,
  `price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `status` INT NOT NULL DEFAULT 0,
  `category_id` BIGINT NULL,
  `description` LONGTEXT NULL,
  `owner_user_id` BIGINT NULL,
  `creator` VARCHAR(64) NOT NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NOT NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `idx_tenant_created` (`tenant_id`, `deleted`, `create_time`),
  KEY `idx_category_id` (`tenant_id`, `category_id`, `deleted`),
  KEY `idx_owner_user_id` (`tenant_id`, `owner_user_id`, `deleted`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='Work crm';

-- Entity: yudao-module-crm/src/main/java/cn/iocoder/yudao/module/crm/dal/dataobject/receivable/CrmReceivableDO.java
CREATE TABLE IF NOT EXISTS `crm_receivable` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `no` VARCHAR(255) NULL,
  `plan_id` BIGINT NULL,
  `customer_id` BIGINT NULL,
  `contract_id` BIGINT NULL,
  `owner_user_id` BIGINT NULL,
  `return_time` DATETIME NULL,
  `return_type` INT NOT NULL DEFAULT 0,
  `price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `remark` LONGTEXT NULL,
  `process_instance_id` VARCHAR(255) NULL,
  `audit_status` INT NOT NULL DEFAULT 0,
  `creator` VARCHAR(64) NOT NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NOT NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `idx_tenant_created` (`tenant_id`, `deleted`, `create_time`),
  KEY `idx_plan_id` (`tenant_id`, `plan_id`, `deleted`),
  KEY `idx_customer_id` (`tenant_id`, `customer_id`, `deleted`),
  KEY `idx_contract_id` (`tenant_id`, `contract_id`, `deleted`),
  KEY `idx_owner_user_id` (`tenant_id`, `owner_user_id`, `deleted`),
  KEY `idx_process_instance_id` (`tenant_id`, `process_instance_id`, `deleted`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='Work crm';

-- Entity: yudao-module-crm/src/main/java/cn/iocoder/yudao/module/crm/dal/dataobject/receivable/CrmReceivablePlanDO.java
CREATE TABLE IF NOT EXISTS `crm_receivable_plan` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `period` INT NOT NULL DEFAULT 0,
  `customer_id` BIGINT NULL,
  `contract_id` BIGINT NULL,
  `owner_user_id` BIGINT NULL,
  `return_time` DATETIME NULL,
  `return_type` INT NOT NULL DEFAULT 0,
  `price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `receivable_id` BIGINT NULL,
  `remind_days` INT NOT NULL DEFAULT 0,
  `remind_time` DATETIME NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NOT NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NOT NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `idx_tenant_created` (`tenant_id`, `deleted`, `create_time`),
  KEY `idx_customer_id` (`tenant_id`, `customer_id`, `deleted`),
  KEY `idx_contract_id` (`tenant_id`, `contract_id`, `deleted`),
  KEY `idx_owner_user_id` (`tenant_id`, `owner_user_id`, `deleted`),
  KEY `idx_receivable_id` (`tenant_id`, `receivable_id`, `deleted`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='Work crm';

-- Entity: yudao-module-erp/src/main/java/cn/iocoder/yudao/module/erp/dal/dataobject/finance/ErpAccountDO.java
CREATE TABLE IF NOT EXISTS `erp_account` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(255) NULL,
  `no` VARCHAR(255) NULL,
  `remark` LONGTEXT NULL,
  `status` INT NOT NULL DEFAULT 0,
  `sort` INT NOT NULL DEFAULT 0,
  `default_status` BIT(1) NOT NULL DEFAULT b'0',
  `creator` VARCHAR(64) NOT NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NOT NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `idx_tenant_created` (`tenant_id`, `deleted`, `create_time`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='Work erp';

-- Entity: yudao-module-erp/src/main/java/cn/iocoder/yudao/module/erp/dal/dataobject/finance/ErpFinancePaymentDO.java
CREATE TABLE IF NOT EXISTS `erp_finance_payment` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `no` VARCHAR(255) NULL,
  `status` INT NOT NULL DEFAULT 0,
  `payment_time` DATETIME NULL,
  `finance_user_id` BIGINT NULL,
  `supplier_id` BIGINT NULL,
  `account_id` BIGINT NULL,
  `total_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `discount_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `payment_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NOT NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NOT NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `idx_tenant_created` (`tenant_id`, `deleted`, `create_time`),
  KEY `idx_finance_user_id` (`tenant_id`, `finance_user_id`, `deleted`),
  KEY `idx_supplier_id` (`tenant_id`, `supplier_id`, `deleted`),
  KEY `idx_account_id` (`tenant_id`, `account_id`, `deleted`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='Work erp';

-- Entity: yudao-module-erp/src/main/java/cn/iocoder/yudao/module/erp/dal/dataobject/finance/ErpFinancePaymentItemDO.java
CREATE TABLE IF NOT EXISTS `erp_finance_payment_item` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `payment_id` BIGINT NULL,
  `biz_type` INT NOT NULL DEFAULT 0,
  `biz_id` BIGINT NULL,
  `biz_no` VARCHAR(255) NULL,
  `total_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `paid_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `payment_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NOT NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NOT NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `idx_tenant_created` (`tenant_id`, `deleted`, `create_time`),
  KEY `idx_payment_id` (`tenant_id`, `payment_id`, `deleted`),
  KEY `idx_biz_id` (`tenant_id`, `biz_id`, `deleted`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='Work erp';

-- Entity: yudao-module-erp/src/main/java/cn/iocoder/yudao/module/erp/dal/dataobject/finance/ErpFinanceReceiptDO.java
CREATE TABLE IF NOT EXISTS `erp_finance_receipt` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `no` VARCHAR(255) NULL,
  `status` INT NOT NULL DEFAULT 0,
  `receipt_time` DATETIME NULL,
  `finance_user_id` BIGINT NULL,
  `customer_id` BIGINT NULL,
  `account_id` BIGINT NULL,
  `total_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `discount_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `receipt_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NOT NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NOT NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `idx_tenant_created` (`tenant_id`, `deleted`, `create_time`),
  KEY `idx_finance_user_id` (`tenant_id`, `finance_user_id`, `deleted`),
  KEY `idx_customer_id` (`tenant_id`, `customer_id`, `deleted`),
  KEY `idx_account_id` (`tenant_id`, `account_id`, `deleted`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='Work erp';

-- Entity: yudao-module-erp/src/main/java/cn/iocoder/yudao/module/erp/dal/dataobject/finance/ErpFinanceReceiptItemDO.java
CREATE TABLE IF NOT EXISTS `erp_finance_receipt_item` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `receipt_id` BIGINT NULL,
  `biz_type` INT NOT NULL DEFAULT 0,
  `biz_id` BIGINT NULL,
  `biz_no` VARCHAR(255) NULL,
  `total_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `receipted_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `receipt_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NOT NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NOT NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `idx_tenant_created` (`tenant_id`, `deleted`, `create_time`),
  KEY `idx_receipt_id` (`tenant_id`, `receipt_id`, `deleted`),
  KEY `idx_biz_id` (`tenant_id`, `biz_id`, `deleted`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='Work erp';

-- Entity: yudao-module-erp/src/main/java/cn/iocoder/yudao/module/erp/dal/dataobject/product/ErpProductCategoryDO.java
CREATE TABLE IF NOT EXISTS `erp_product_category` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `parent_id` BIGINT NULL,
  `name` VARCHAR(255) NULL,
  `code` VARCHAR(255) NULL,
  `sort` INT NOT NULL DEFAULT 0,
  `status` INT NOT NULL DEFAULT 0,
  `creator` VARCHAR(64) NOT NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NOT NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `idx_tenant_created` (`tenant_id`, `deleted`, `create_time`),
  KEY `idx_parent_id` (`tenant_id`, `parent_id`, `deleted`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='Work erp';

-- Entity: yudao-module-erp/src/main/java/cn/iocoder/yudao/module/erp/dal/dataobject/product/ErpProductDO.java
CREATE TABLE IF NOT EXISTS `erp_product` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(255) NULL,
  `bar_code` VARCHAR(255) NULL,
  `category_id` BIGINT NULL,
  `unit_id` BIGINT NULL,
  `status` INT NOT NULL DEFAULT 0,
  `standard` VARCHAR(255) NULL,
  `remark` LONGTEXT NULL,
  `expiry_day` INT NOT NULL DEFAULT 0,
  `weight` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `purchase_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `sale_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `min_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `creator` VARCHAR(64) NOT NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NOT NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `idx_tenant_created` (`tenant_id`, `deleted`, `create_time`),
  KEY `idx_category_id` (`tenant_id`, `category_id`, `deleted`),
  KEY `idx_unit_id` (`tenant_id`, `unit_id`, `deleted`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='Work erp';

-- Entity: yudao-module-erp/src/main/java/cn/iocoder/yudao/module/erp/dal/dataobject/product/ErpProductUnitDO.java
CREATE TABLE IF NOT EXISTS `erp_product_unit` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(255) NULL,
  `status` INT NOT NULL DEFAULT 0,
  `creator` VARCHAR(64) NOT NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NOT NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `idx_tenant_created` (`tenant_id`, `deleted`, `create_time`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='Work erp';

-- Entity: yudao-module-erp/src/main/java/cn/iocoder/yudao/module/erp/dal/dataobject/purchase/ErpPurchaseInDO.java
CREATE TABLE IF NOT EXISTS `erp_purchase_in` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `no` VARCHAR(255) NULL,
  `status` INT NOT NULL DEFAULT 0,
  `supplier_id` BIGINT NULL,
  `account_id` BIGINT NULL,
  `in_time` DATETIME NULL,
  `order_id` BIGINT NULL,
  `order_no` VARCHAR(255) NULL,
  `total_count` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `total_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `payment_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `total_product_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `total_tax_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `discount_percent` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `discount_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `other_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `file_url` VARCHAR(1024) NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NOT NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NOT NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `idx_tenant_created` (`tenant_id`, `deleted`, `create_time`),
  KEY `idx_supplier_id` (`tenant_id`, `supplier_id`, `deleted`),
  KEY `idx_account_id` (`tenant_id`, `account_id`, `deleted`),
  KEY `idx_order_id` (`tenant_id`, `order_id`, `deleted`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='Work erp';

-- Entity: yudao-module-erp/src/main/java/cn/iocoder/yudao/module/erp/dal/dataobject/purchase/ErpPurchaseInItemDO.java
CREATE TABLE IF NOT EXISTS `erp_purchase_in_items` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `in_id` BIGINT NULL,
  `order_item_id` BIGINT NULL,
  `warehouse_id` BIGINT NULL,
  `product_id` BIGINT NULL,
  `product_unit_id` BIGINT NULL,
  `product_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `count` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `total_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `tax_percent` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `tax_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NOT NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NOT NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `idx_tenant_created` (`tenant_id`, `deleted`, `create_time`),
  KEY `idx_in_id` (`tenant_id`, `in_id`, `deleted`),
  KEY `idx_order_item_id` (`tenant_id`, `order_item_id`, `deleted`),
  KEY `idx_warehouse_id` (`tenant_id`, `warehouse_id`, `deleted`),
  KEY `idx_product_id` (`tenant_id`, `product_id`, `deleted`),
  KEY `idx_product_unit_id` (`tenant_id`, `product_unit_id`, `deleted`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='Work erp';

-- Entity: yudao-module-erp/src/main/java/cn/iocoder/yudao/module/erp/dal/dataobject/purchase/ErpPurchaseOrderDO.java
CREATE TABLE IF NOT EXISTS `erp_purchase_order` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `no` VARCHAR(255) NULL,
  `status` INT NOT NULL DEFAULT 0,
  `supplier_id` BIGINT NULL,
  `account_id` BIGINT NULL,
  `order_time` DATETIME NULL,
  `total_count` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `total_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `total_product_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `total_tax_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `discount_percent` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `discount_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `deposit_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `file_url` VARCHAR(1024) NULL,
  `remark` LONGTEXT NULL,
  `in_count` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `return_count` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `creator` VARCHAR(64) NOT NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NOT NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `idx_tenant_created` (`tenant_id`, `deleted`, `create_time`),
  KEY `idx_supplier_id` (`tenant_id`, `supplier_id`, `deleted`),
  KEY `idx_account_id` (`tenant_id`, `account_id`, `deleted`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='Work erp';

-- Entity: yudao-module-erp/src/main/java/cn/iocoder/yudao/module/erp/dal/dataobject/purchase/ErpPurchaseOrderItemDO.java
CREATE TABLE IF NOT EXISTS `erp_purchase_order_items` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `order_id` BIGINT NULL,
  `product_id` BIGINT NULL,
  `product_unit_id` BIGINT NULL,
  `product_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `count` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `total_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `tax_percent` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `tax_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `remark` LONGTEXT NULL,
  `in_count` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `return_count` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `creator` VARCHAR(64) NOT NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NOT NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `idx_tenant_created` (`tenant_id`, `deleted`, `create_time`),
  KEY `idx_order_id` (`tenant_id`, `order_id`, `deleted`),
  KEY `idx_product_id` (`tenant_id`, `product_id`, `deleted`),
  KEY `idx_product_unit_id` (`tenant_id`, `product_unit_id`, `deleted`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='Work erp';

-- Entity: yudao-module-erp/src/main/java/cn/iocoder/yudao/module/erp/dal/dataobject/purchase/ErpPurchaseReturnDO.java
CREATE TABLE IF NOT EXISTS `erp_purchase_return` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `no` VARCHAR(255) NULL,
  `status` INT NOT NULL DEFAULT 0,
  `supplier_id` BIGINT NULL,
  `account_id` BIGINT NULL,
  `return_time` DATETIME NULL,
  `order_id` BIGINT NULL,
  `order_no` VARCHAR(255) NULL,
  `total_count` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `total_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `refund_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `total_product_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `total_tax_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `discount_percent` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `discount_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `other_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `file_url` VARCHAR(1024) NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NOT NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NOT NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `idx_tenant_created` (`tenant_id`, `deleted`, `create_time`),
  KEY `idx_supplier_id` (`tenant_id`, `supplier_id`, `deleted`),
  KEY `idx_account_id` (`tenant_id`, `account_id`, `deleted`),
  KEY `idx_order_id` (`tenant_id`, `order_id`, `deleted`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='Work erp';

-- Entity: yudao-module-erp/src/main/java/cn/iocoder/yudao/module/erp/dal/dataobject/purchase/ErpPurchaseReturnItemDO.java
CREATE TABLE IF NOT EXISTS `erp_purchase_return_items` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `return_id` BIGINT NULL,
  `order_item_id` BIGINT NULL,
  `warehouse_id` BIGINT NULL,
  `product_id` BIGINT NULL,
  `product_unit_id` BIGINT NULL,
  `product_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `count` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `total_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `tax_percent` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `tax_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NOT NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NOT NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `idx_tenant_created` (`tenant_id`, `deleted`, `create_time`),
  KEY `idx_return_id` (`tenant_id`, `return_id`, `deleted`),
  KEY `idx_order_item_id` (`tenant_id`, `order_item_id`, `deleted`),
  KEY `idx_warehouse_id` (`tenant_id`, `warehouse_id`, `deleted`),
  KEY `idx_product_id` (`tenant_id`, `product_id`, `deleted`),
  KEY `idx_product_unit_id` (`tenant_id`, `product_unit_id`, `deleted`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='Work erp';

-- Entity: yudao-module-erp/src/main/java/cn/iocoder/yudao/module/erp/dal/dataobject/purchase/ErpSupplierDO.java
CREATE TABLE IF NOT EXISTS `erp_supplier` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(255) NULL,
  `contact` VARCHAR(255) NULL,
  `mobile` VARCHAR(255) NULL,
  `telephone` VARCHAR(255) NULL,
  `email` VARCHAR(255) NULL,
  `fax` VARCHAR(255) NULL,
  `remark` LONGTEXT NULL,
  `status` INT NOT NULL DEFAULT 0,
  `sort` INT NOT NULL DEFAULT 0,
  `tax_no` VARCHAR(255) NULL,
  `tax_percent` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `bank_name` VARCHAR(255) NULL,
  `bank_account` VARCHAR(255) NULL,
  `bank_address` VARCHAR(255) NULL,
  `creator` VARCHAR(64) NOT NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NOT NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `idx_tenant_created` (`tenant_id`, `deleted`, `create_time`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='Work erp';

-- Entity: yudao-module-erp/src/main/java/cn/iocoder/yudao/module/erp/dal/dataobject/sale/ErpCustomerDO.java
CREATE TABLE IF NOT EXISTS `erp_customer` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(255) NULL,
  `contact` VARCHAR(255) NULL,
  `mobile` VARCHAR(255) NULL,
  `telephone` VARCHAR(255) NULL,
  `email` VARCHAR(255) NULL,
  `fax` VARCHAR(255) NULL,
  `remark` LONGTEXT NULL,
  `status` INT NOT NULL DEFAULT 0,
  `sort` INT NOT NULL DEFAULT 0,
  `tax_no` VARCHAR(255) NULL,
  `tax_percent` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `bank_name` VARCHAR(255) NULL,
  `bank_account` VARCHAR(255) NULL,
  `bank_address` VARCHAR(255) NULL,
  `creator` VARCHAR(64) NOT NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NOT NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `idx_tenant_created` (`tenant_id`, `deleted`, `create_time`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='Work erp';

-- Entity: yudao-module-erp/src/main/java/cn/iocoder/yudao/module/erp/dal/dataobject/sale/ErpSaleOrderDO.java
CREATE TABLE IF NOT EXISTS `erp_sale_order` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `no` VARCHAR(255) NULL,
  `status` INT NOT NULL DEFAULT 0,
  `customer_id` BIGINT NULL,
  `account_id` BIGINT NULL,
  `sale_user_id` BIGINT NULL,
  `order_time` DATETIME NULL,
  `total_count` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `total_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `total_product_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `total_tax_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `discount_percent` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `discount_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `deposit_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `file_url` VARCHAR(1024) NULL,
  `remark` LONGTEXT NULL,
  `out_count` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `return_count` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `creator` VARCHAR(64) NOT NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NOT NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `idx_tenant_created` (`tenant_id`, `deleted`, `create_time`),
  KEY `idx_customer_id` (`tenant_id`, `customer_id`, `deleted`),
  KEY `idx_account_id` (`tenant_id`, `account_id`, `deleted`),
  KEY `idx_sale_user_id` (`tenant_id`, `sale_user_id`, `deleted`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='Work erp';

-- Entity: yudao-module-erp/src/main/java/cn/iocoder/yudao/module/erp/dal/dataobject/sale/ErpSaleOrderItemDO.java
CREATE TABLE IF NOT EXISTS `erp_sale_order_items` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `order_id` BIGINT NULL,
  `product_id` BIGINT NULL,
  `product_unit_id` BIGINT NULL,
  `product_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `count` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `total_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `tax_percent` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `tax_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `remark` LONGTEXT NULL,
  `out_count` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `return_count` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `creator` VARCHAR(64) NOT NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NOT NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `idx_tenant_created` (`tenant_id`, `deleted`, `create_time`),
  KEY `idx_order_id` (`tenant_id`, `order_id`, `deleted`),
  KEY `idx_product_id` (`tenant_id`, `product_id`, `deleted`),
  KEY `idx_product_unit_id` (`tenant_id`, `product_unit_id`, `deleted`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='Work erp';

-- Entity: yudao-module-erp/src/main/java/cn/iocoder/yudao/module/erp/dal/dataobject/sale/ErpSaleOutDO.java
CREATE TABLE IF NOT EXISTS `erp_sale_out` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `no` VARCHAR(255) NULL,
  `status` INT NOT NULL DEFAULT 0,
  `customer_id` BIGINT NULL,
  `account_id` BIGINT NULL,
  `sale_user_id` BIGINT NULL,
  `out_time` DATETIME NULL,
  `order_id` BIGINT NULL,
  `order_no` VARCHAR(255) NULL,
  `total_count` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `total_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `receipt_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `total_product_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `total_tax_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `discount_percent` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `discount_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `other_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `file_url` VARCHAR(1024) NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NOT NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NOT NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `idx_tenant_created` (`tenant_id`, `deleted`, `create_time`),
  KEY `idx_customer_id` (`tenant_id`, `customer_id`, `deleted`),
  KEY `idx_account_id` (`tenant_id`, `account_id`, `deleted`),
  KEY `idx_sale_user_id` (`tenant_id`, `sale_user_id`, `deleted`),
  KEY `idx_order_id` (`tenant_id`, `order_id`, `deleted`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='Work erp';

-- Entity: yudao-module-erp/src/main/java/cn/iocoder/yudao/module/erp/dal/dataobject/sale/ErpSaleOutItemDO.java
CREATE TABLE IF NOT EXISTS `erp_sale_out_items` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `out_id` BIGINT NULL,
  `order_item_id` BIGINT NULL,
  `warehouse_id` BIGINT NULL,
  `product_id` BIGINT NULL,
  `product_unit_id` BIGINT NULL,
  `product_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `count` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `total_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `tax_percent` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `tax_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NOT NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NOT NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `idx_tenant_created` (`tenant_id`, `deleted`, `create_time`),
  KEY `idx_out_id` (`tenant_id`, `out_id`, `deleted`),
  KEY `idx_order_item_id` (`tenant_id`, `order_item_id`, `deleted`),
  KEY `idx_warehouse_id` (`tenant_id`, `warehouse_id`, `deleted`),
  KEY `idx_product_id` (`tenant_id`, `product_id`, `deleted`),
  KEY `idx_product_unit_id` (`tenant_id`, `product_unit_id`, `deleted`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='Work erp';

-- Entity: yudao-module-erp/src/main/java/cn/iocoder/yudao/module/erp/dal/dataobject/sale/ErpSaleReturnDO.java
CREATE TABLE IF NOT EXISTS `erp_sale_return` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `no` VARCHAR(255) NULL,
  `status` INT NOT NULL DEFAULT 0,
  `customer_id` BIGINT NULL,
  `account_id` BIGINT NULL,
  `sale_user_id` BIGINT NULL,
  `return_time` DATETIME NULL,
  `order_id` BIGINT NULL,
  `order_no` VARCHAR(255) NULL,
  `total_count` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `total_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `refund_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `total_product_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `total_tax_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `discount_percent` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `discount_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `other_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `file_url` VARCHAR(1024) NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NOT NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NOT NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `idx_tenant_created` (`tenant_id`, `deleted`, `create_time`),
  KEY `idx_customer_id` (`tenant_id`, `customer_id`, `deleted`),
  KEY `idx_account_id` (`tenant_id`, `account_id`, `deleted`),
  KEY `idx_sale_user_id` (`tenant_id`, `sale_user_id`, `deleted`),
  KEY `idx_order_id` (`tenant_id`, `order_id`, `deleted`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='Work erp';

-- Entity: yudao-module-erp/src/main/java/cn/iocoder/yudao/module/erp/dal/dataobject/sale/ErpSaleReturnItemDO.java
CREATE TABLE IF NOT EXISTS `erp_sale_return_items` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `return_id` BIGINT NULL,
  `order_item_id` BIGINT NULL,
  `warehouse_id` BIGINT NULL,
  `product_id` BIGINT NULL,
  `product_unit_id` BIGINT NULL,
  `product_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `count` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `total_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `tax_percent` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `tax_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NOT NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NOT NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `idx_tenant_created` (`tenant_id`, `deleted`, `create_time`),
  KEY `idx_return_id` (`tenant_id`, `return_id`, `deleted`),
  KEY `idx_order_item_id` (`tenant_id`, `order_item_id`, `deleted`),
  KEY `idx_warehouse_id` (`tenant_id`, `warehouse_id`, `deleted`),
  KEY `idx_product_id` (`tenant_id`, `product_id`, `deleted`),
  KEY `idx_product_unit_id` (`tenant_id`, `product_unit_id`, `deleted`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='Work erp';

-- Entity: yudao-module-erp/src/main/java/cn/iocoder/yudao/module/erp/dal/dataobject/stock/ErpStockCheckDO.java
CREATE TABLE IF NOT EXISTS `erp_stock_check` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `no` VARCHAR(255) NULL,
  `check_time` DATETIME NULL,
  `total_count` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `total_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `status` INT NOT NULL DEFAULT 0,
  `remark` LONGTEXT NULL,
  `file_url` VARCHAR(1024) NULL,
  `creator` VARCHAR(64) NOT NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NOT NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `idx_tenant_created` (`tenant_id`, `deleted`, `create_time`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='Work erp';

-- Entity: yudao-module-erp/src/main/java/cn/iocoder/yudao/module/erp/dal/dataobject/stock/ErpStockCheckItemDO.java
CREATE TABLE IF NOT EXISTS `erp_stock_check_item` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `check_id` BIGINT NULL,
  `warehouse_id` BIGINT NULL,
  `product_id` BIGINT NULL,
  `product_unit_id` BIGINT NULL,
  `product_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `stock_count` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `actual_count` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `count` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `total_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NOT NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NOT NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `idx_tenant_created` (`tenant_id`, `deleted`, `create_time`),
  KEY `idx_check_id` (`tenant_id`, `check_id`, `deleted`),
  KEY `idx_warehouse_id` (`tenant_id`, `warehouse_id`, `deleted`),
  KEY `idx_product_id` (`tenant_id`, `product_id`, `deleted`),
  KEY `idx_product_unit_id` (`tenant_id`, `product_unit_id`, `deleted`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='Work erp';

-- Entity: yudao-module-erp/src/main/java/cn/iocoder/yudao/module/erp/dal/dataobject/stock/ErpStockDO.java
CREATE TABLE IF NOT EXISTS `erp_stock` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `product_id` BIGINT NULL,
  `warehouse_id` BIGINT NULL,
  `count` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `creator` VARCHAR(64) NOT NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NOT NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `idx_tenant_created` (`tenant_id`, `deleted`, `create_time`),
  KEY `idx_product_id` (`tenant_id`, `product_id`, `deleted`),
  KEY `idx_warehouse_id` (`tenant_id`, `warehouse_id`, `deleted`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='Work erp';

-- Entity: yudao-module-erp/src/main/java/cn/iocoder/yudao/module/erp/dal/dataobject/stock/ErpStockInDO.java
CREATE TABLE IF NOT EXISTS `erp_stock_in` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `no` VARCHAR(255) NULL,
  `supplier_id` BIGINT NULL,
  `in_time` DATETIME NULL,
  `total_count` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `total_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `status` INT NOT NULL DEFAULT 0,
  `remark` LONGTEXT NULL,
  `file_url` VARCHAR(1024) NULL,
  `creator` VARCHAR(64) NOT NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NOT NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `idx_tenant_created` (`tenant_id`, `deleted`, `create_time`),
  KEY `idx_supplier_id` (`tenant_id`, `supplier_id`, `deleted`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='Work erp';

-- Entity: yudao-module-erp/src/main/java/cn/iocoder/yudao/module/erp/dal/dataobject/stock/ErpStockInItemDO.java
CREATE TABLE IF NOT EXISTS `erp_stock_in_item` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `in_id` BIGINT NULL,
  `warehouse_id` BIGINT NULL,
  `product_id` BIGINT NULL,
  `product_unit_id` BIGINT NULL,
  `product_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `count` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `total_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NOT NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NOT NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `idx_tenant_created` (`tenant_id`, `deleted`, `create_time`),
  KEY `idx_in_id` (`tenant_id`, `in_id`, `deleted`),
  KEY `idx_warehouse_id` (`tenant_id`, `warehouse_id`, `deleted`),
  KEY `idx_product_id` (`tenant_id`, `product_id`, `deleted`),
  KEY `idx_product_unit_id` (`tenant_id`, `product_unit_id`, `deleted`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='Work erp';

-- Entity: yudao-module-erp/src/main/java/cn/iocoder/yudao/module/erp/dal/dataobject/stock/ErpStockMoveDO.java
CREATE TABLE IF NOT EXISTS `erp_stock_move` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `no` VARCHAR(255) NULL,
  `move_time` DATETIME NULL,
  `total_count` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `total_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `status` INT NOT NULL DEFAULT 0,
  `remark` LONGTEXT NULL,
  `file_url` VARCHAR(1024) NULL,
  `creator` VARCHAR(64) NOT NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NOT NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `idx_tenant_created` (`tenant_id`, `deleted`, `create_time`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='Work erp';

-- Entity: yudao-module-erp/src/main/java/cn/iocoder/yudao/module/erp/dal/dataobject/stock/ErpStockMoveItemDO.java
CREATE TABLE IF NOT EXISTS `erp_stock_move_item` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `move_id` BIGINT NULL,
  `from_warehouse_id` BIGINT NULL,
  `to_warehouse_id` BIGINT NULL,
  `product_id` BIGINT NULL,
  `product_unit_id` BIGINT NULL,
  `product_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `count` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `total_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NOT NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NOT NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `idx_tenant_created` (`tenant_id`, `deleted`, `create_time`),
  KEY `idx_move_id` (`tenant_id`, `move_id`, `deleted`),
  KEY `idx_from_warehouse_id` (`tenant_id`, `from_warehouse_id`, `deleted`),
  KEY `idx_to_warehouse_id` (`tenant_id`, `to_warehouse_id`, `deleted`),
  KEY `idx_product_id` (`tenant_id`, `product_id`, `deleted`),
  KEY `idx_product_unit_id` (`tenant_id`, `product_unit_id`, `deleted`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='Work erp';

-- Entity: yudao-module-erp/src/main/java/cn/iocoder/yudao/module/erp/dal/dataobject/stock/ErpStockOutDO.java
CREATE TABLE IF NOT EXISTS `erp_stock_out` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `no` VARCHAR(255) NULL,
  `customer_id` BIGINT NULL,
  `out_time` DATETIME NULL,
  `total_count` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `total_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `status` INT NOT NULL DEFAULT 0,
  `remark` LONGTEXT NULL,
  `file_url` VARCHAR(1024) NULL,
  `creator` VARCHAR(64) NOT NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NOT NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `idx_tenant_created` (`tenant_id`, `deleted`, `create_time`),
  KEY `idx_customer_id` (`tenant_id`, `customer_id`, `deleted`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='Work erp';

-- Entity: yudao-module-erp/src/main/java/cn/iocoder/yudao/module/erp/dal/dataobject/stock/ErpStockOutItemDO.java
CREATE TABLE IF NOT EXISTS `erp_stock_out_item` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `out_id` BIGINT NULL,
  `warehouse_id` BIGINT NULL,
  `product_id` BIGINT NULL,
  `product_unit_id` BIGINT NULL,
  `product_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `count` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `total_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NOT NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NOT NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `idx_tenant_created` (`tenant_id`, `deleted`, `create_time`),
  KEY `idx_out_id` (`tenant_id`, `out_id`, `deleted`),
  KEY `idx_warehouse_id` (`tenant_id`, `warehouse_id`, `deleted`),
  KEY `idx_product_id` (`tenant_id`, `product_id`, `deleted`),
  KEY `idx_product_unit_id` (`tenant_id`, `product_unit_id`, `deleted`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='Work erp';

-- Entity: yudao-module-erp/src/main/java/cn/iocoder/yudao/module/erp/dal/dataobject/stock/ErpStockRecordDO.java
CREATE TABLE IF NOT EXISTS `erp_stock_record` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `product_id` BIGINT NULL,
  `warehouse_id` BIGINT NULL,
  `count` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `total_count` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `biz_type` INT NOT NULL DEFAULT 0,
  `biz_id` BIGINT NULL,
  `biz_item_id` BIGINT NULL,
  `biz_no` VARCHAR(255) NULL,
  `creator` VARCHAR(64) NOT NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NOT NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `idx_tenant_created` (`tenant_id`, `deleted`, `create_time`),
  KEY `idx_product_id` (`tenant_id`, `product_id`, `deleted`),
  KEY `idx_warehouse_id` (`tenant_id`, `warehouse_id`, `deleted`),
  KEY `idx_biz_id` (`tenant_id`, `biz_id`, `deleted`),
  KEY `idx_biz_item_id` (`tenant_id`, `biz_item_id`, `deleted`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='Work erp';

-- Entity: yudao-module-erp/src/main/java/cn/iocoder/yudao/module/erp/dal/dataobject/stock/ErpWarehouseDO.java
CREATE TABLE IF NOT EXISTS `erp_warehouse` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(255) NULL,
  `address` VARCHAR(255) NULL,
  `sort` BIGINT NULL,
  `remark` LONGTEXT NULL,
  `principal` VARCHAR(255) NULL,
  `warehouse_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `truckage_price` DECIMAL(24,6) NOT NULL DEFAULT 0,
  `status` INT NOT NULL DEFAULT 0,
  `default_status` BIT(1) NOT NULL DEFAULT b'0',
  `creator` VARCHAR(64) NOT NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NOT NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `idx_tenant_created` (`tenant_id`, `deleted`, `create_time`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='Work erp';

-- Entity: yudao-module-bpm/src/main/java/cn/iocoder/yudao/module/bpm/dal/dataobject/definition/BpmCategoryDO.java
CREATE TABLE IF NOT EXISTS `bpm_category` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(255) NULL,
  `code` VARCHAR(255) NULL,
  `description` LONGTEXT NULL,
  `status` INT NOT NULL DEFAULT 0,
  `sort` INT NOT NULL DEFAULT 0,
  `creator` VARCHAR(64) NOT NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NOT NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `idx_tenant_created` (`tenant_id`, `deleted`, `create_time`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='Work bpm';

-- Entity: yudao-module-bpm/src/main/java/cn/iocoder/yudao/module/bpm/dal/dataobject/definition/BpmFormDO.java
CREATE TABLE IF NOT EXISTS `bpm_form` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(255) NULL,
  `status` INT NOT NULL DEFAULT 0,
  `conf` LONGTEXT NULL,
  `fields` LONGTEXT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NOT NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NOT NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `idx_tenant_created` (`tenant_id`, `deleted`, `create_time`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='Work bpm';

-- Entity: yudao-module-bpm/src/main/java/cn/iocoder/yudao/module/bpm/dal/dataobject/definition/BpmProcessDefinitionInfoDO.java
CREATE TABLE IF NOT EXISTS `bpm_process_definition_info` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `process_definition_id` VARCHAR(255) NULL,
  `model_id` VARCHAR(255) NULL,
  `model_type` INT NOT NULL DEFAULT 0,
  `category` VARCHAR(255) NULL,
  `icon` VARCHAR(255) NULL,
  `description` LONGTEXT NULL,
  `form_type` INT NOT NULL DEFAULT 0,
  `form_id` BIGINT NULL,
  `form_conf` LONGTEXT NULL,
  `form_fields` LONGTEXT NULL,
  `form_custom_create_path` VARCHAR(1024) NULL,
  `form_custom_view_path` VARCHAR(1024) NULL,
  `simple_model` LONGTEXT NULL,
  `visible` BIT(1) NOT NULL DEFAULT b'0',
  `sort` BIGINT NULL,
  `start_user_ids` LONGTEXT NULL,
  `start_dept_ids` LONGTEXT NULL,
  `manager_user_ids` LONGTEXT NULL,
  `allow_cancel_running_process` BIT(1) NOT NULL DEFAULT b'0',
  `allow_withdraw_task` BIT(1) NOT NULL DEFAULT b'0',
  `process_id_rule` LONGTEXT NULL,
  `auto_approval_type` INT NOT NULL DEFAULT 0,
  `title_setting` LONGTEXT NULL,
  `summary_setting` LONGTEXT NULL,
  `process_before_trigger_setting` LONGTEXT NULL,
  `process_after_trigger_setting` LONGTEXT NULL,
  `task_before_trigger_setting` LONGTEXT NULL,
  `task_after_trigger_setting` LONGTEXT NULL,
  `print_template_setting` LONGTEXT NULL,
  `creator` VARCHAR(64) NOT NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NOT NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `idx_tenant_created` (`tenant_id`, `deleted`, `create_time`),
  KEY `idx_process_definition_id` (`tenant_id`, `process_definition_id`, `deleted`),
  KEY `idx_model_id` (`tenant_id`, `model_id`, `deleted`),
  KEY `idx_form_id` (`tenant_id`, `form_id`, `deleted`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='Work bpm';

-- Entity: yudao-module-bpm/src/main/java/cn/iocoder/yudao/module/bpm/dal/dataobject/definition/BpmProcessExpressionDO.java
CREATE TABLE IF NOT EXISTS `bpm_process_expression` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(255) NULL,
  `status` INT NOT NULL DEFAULT 0,
  `expression` LONGTEXT NULL,
  `creator` VARCHAR(64) NOT NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NOT NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `idx_tenant_created` (`tenant_id`, `deleted`, `create_time`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='Work bpm';

-- Entity: yudao-module-bpm/src/main/java/cn/iocoder/yudao/module/bpm/dal/dataobject/definition/BpmProcessListenerDO.java
CREATE TABLE IF NOT EXISTS `bpm_process_listener` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(255) NULL,
  `status` INT NOT NULL DEFAULT 0,
  `type` VARCHAR(255) NULL,
  `event` VARCHAR(255) NULL,
  `value_type` VARCHAR(255) NULL,
  `value` LONGTEXT NULL,
  `creator` VARCHAR(64) NOT NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NOT NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `idx_tenant_created` (`tenant_id`, `deleted`, `create_time`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='Work bpm';

-- Entity: yudao-module-bpm/src/main/java/cn/iocoder/yudao/module/bpm/dal/dataobject/definition/BpmUserGroupDO.java
CREATE TABLE IF NOT EXISTS `bpm_user_group` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(255) NULL,
  `description` LONGTEXT NULL,
  `status` INT NOT NULL DEFAULT 0,
  `user_ids` LONGTEXT NULL,
  `creator` VARCHAR(64) NOT NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NOT NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `idx_tenant_created` (`tenant_id`, `deleted`, `create_time`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='Work bpm';

-- Entity: yudao-module-bpm/src/main/java/cn/iocoder/yudao/module/bpm/dal/dataobject/oa/BpmOALeaveDO.java
CREATE TABLE IF NOT EXISTS `bpm_oa_leave` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `user_id` BIGINT NULL,
  `type` INT NOT NULL DEFAULT 0,
  `reason` VARCHAR(255) NULL,
  `start_time` DATETIME NULL,
  `end_time` DATETIME NULL,
  `day` BIGINT NULL,
  `status` INT NOT NULL DEFAULT 0,
  `process_instance_id` VARCHAR(255) NULL,
  `creator` VARCHAR(64) NOT NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NOT NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `idx_tenant_created` (`tenant_id`, `deleted`, `create_time`),
  KEY `idx_user_id` (`tenant_id`, `user_id`, `deleted`),
  KEY `idx_process_instance_id` (`tenant_id`, `process_instance_id`, `deleted`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='Work bpm';

-- Entity: yudao-module-bpm/src/main/java/cn/iocoder/yudao/module/bpm/dal/dataobject/task/BpmProcessInstanceCopyDO.java
CREATE TABLE IF NOT EXISTS `bpm_process_instance_copy` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `start_user_id` BIGINT NULL,
  `process_instance_name` VARCHAR(255) NULL,
  `process_instance_id` VARCHAR(255) NULL,
  `process_definition_id` VARCHAR(255) NULL,
  `category` VARCHAR(255) NULL,
  `activity_id` VARCHAR(255) NULL,
  `activity_name` VARCHAR(255) NULL,
  `task_id` VARCHAR(255) NULL,
  `user_id` BIGINT NULL,
  `reason` VARCHAR(255) NULL,
  `creator` VARCHAR(64) NOT NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NOT NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `idx_tenant_created` (`tenant_id`, `deleted`, `create_time`),
  KEY `idx_start_user_id` (`tenant_id`, `start_user_id`, `deleted`),
  KEY `idx_process_instance_id` (`tenant_id`, `process_instance_id`, `deleted`),
  KEY `idx_process_definition_id` (`tenant_id`, `process_definition_id`, `deleted`),
  KEY `idx_activity_id` (`tenant_id`, `activity_id`, `deleted`),
  KEY `idx_task_id` (`tenant_id`, `task_id`, `deleted`),
  KEY `idx_user_id` (`tenant_id`, `user_id`, `deleted`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='Work bpm';
