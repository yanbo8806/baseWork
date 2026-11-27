-- Independently authored from pinned public MIT entity contracts.
-- Additive module enablement; existing records and tables are preserved.
SET NAMES utf8mb4;

-- Source: yudao-module-oa/src/main/java/cn/iocoder/yudao/module/oa/dal/dataobject/announcement/OaAnnouncementDO.java
CREATE TABLE IF NOT EXISTS `oa_announcement` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `type` INT NULL,
  `priority` INT NULL,
  `title` VARCHAR(255) NULL,
  `content` LONGTEXT NULL,
  `url` LONGTEXT NULL,
  `top` BIT(1) NOT NULL DEFAULT b'0',
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-oa/src/main/java/cn/iocoder/yudao/module/oa/dal/dataobject/announcement/OaAnnouncementReceiverDO.java
CREATE TABLE IF NOT EXISTS `oa_announcement_receiver` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `announcement_id` BIGINT NULL,
  `receiver_user_id` BIGINT NULL,
  `read_status` BIT(1) NOT NULL DEFAULT b'0',
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_announcement_id (tenant_id,`announcement_id`,deleted),
  KEY idx_receiver_user_id (tenant_id,`receiver_user_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-oa/src/main/java/cn/iocoder/yudao/module/oa/dal/dataobject/attendance/OaAttendanceDO.java
CREATE TABLE IF NOT EXISTS `oa_attendance` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `user_id` BIGINT NULL,
  `type` INT NULL,
  `status` INT NULL,
  `attendance_time` DATETIME(3) NULL,
  `attendance_ip` LONGTEXT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_user_id (tenant_id,`user_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-oa/src/main/java/cn/iocoder/yudao/module/oa/dal/dataobject/contact/OaContactCategoryDO.java
CREATE TABLE IF NOT EXISTS `oa_contact_category` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `user_id` BIGINT NULL,
  `name` VARCHAR(255) NULL,
  `sort` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_user_id (tenant_id,`user_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-oa/src/main/java/cn/iocoder/yudao/module/oa/dal/dataobject/contact/OaContactDO.java
CREATE TABLE IF NOT EXISTS `oa_contact` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `category_id` BIGINT NULL,
  `name` VARCHAR(255) NULL,
  `pinyin` LONGTEXT NULL,
  `sex` INT NULL,
  `mobile` VARCHAR(255) NULL,
  `email` VARCHAR(255) NULL,
  `address` LONGTEXT NULL,
  `company_name` VARCHAR(255) NULL,
  `company_phone` LONGTEXT NULL,
  `avatar` LONGTEXT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_category_id (tenant_id,`category_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-oa/src/main/java/cn/iocoder/yudao/module/oa/dal/dataobject/contact/OaContactShareDO.java
CREATE TABLE IF NOT EXISTS `oa_contact_share` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `contact_id` BIGINT NULL,
  `user_id` BIGINT NULL,
  `category_id` BIGINT NULL,
  `handle_status` BIT(1) NOT NULL DEFAULT b'0',
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_category_id (tenant_id,`category_id`,deleted),
  KEY idx_contact_id (tenant_id,`contact_id`,deleted),
  KEY idx_user_id (tenant_id,`user_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-oa/src/main/java/cn/iocoder/yudao/module/oa/dal/dataobject/discussion/OaDiscussionDO.java
CREATE TABLE IF NOT EXISTS `oa_discussion` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `user_id` BIGINT NULL,
  `type` INT NULL,
  `title` VARCHAR(255) NULL,
  `content` LONGTEXT NULL,
  `file_urls` LONGTEXT NULL,
  `visit_count` INT NULL,
  `vote_multiple` BIT(1) NOT NULL DEFAULT b'0',
  `vote_start_time` DATETIME(3) NULL,
  `vote_end_time` DATETIME(3) NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_user_id (tenant_id,`user_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-oa/src/main/java/cn/iocoder/yudao/module/oa/dal/dataobject/discussion/OaDiscussionLikeDO.java
CREATE TABLE IF NOT EXISTS `oa_discussion_like` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `discussion_id` BIGINT NULL,
  `reply_id` BIGINT NULL,
  `user_id` BIGINT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_discussion_id (tenant_id,`discussion_id`,deleted),
  KEY idx_reply_id (tenant_id,`reply_id`,deleted),
  KEY idx_user_id (tenant_id,`user_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-oa/src/main/java/cn/iocoder/yudao/module/oa/dal/dataobject/discussion/OaDiscussionReplyDO.java
CREATE TABLE IF NOT EXISTS `oa_discussion_reply` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `discussion_id` BIGINT NULL,
  `user_id` BIGINT NULL,
  `parent_id` BIGINT NULL,
  `reply_user_id` BIGINT NULL,
  `content` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_discussion_id (tenant_id,`discussion_id`,deleted),
  KEY idx_parent_id (tenant_id,`parent_id`,deleted),
  KEY idx_reply_user_id (tenant_id,`reply_user_id`,deleted),
  KEY idx_user_id (tenant_id,`user_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-oa/src/main/java/cn/iocoder/yudao/module/oa/dal/dataobject/discussion/OaVoteOptionDO.java
CREATE TABLE IF NOT EXISTS `oa_vote_option` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `discussion_id` BIGINT NULL,
  `title` VARCHAR(255) NULL,
  `color` LONGTEXT NULL,
  `sort` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_discussion_id (tenant_id,`discussion_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-oa/src/main/java/cn/iocoder/yudao/module/oa/dal/dataobject/discussion/OaVoteRecordDO.java
CREATE TABLE IF NOT EXISTS `oa_vote_record` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `discussion_id` BIGINT NULL,
  `option_id` BIGINT NULL,
  `user_id` BIGINT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_discussion_id (tenant_id,`discussion_id`,deleted),
  KEY idx_option_id (tenant_id,`option_id`,deleted),
  KEY idx_user_id (tenant_id,`user_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-oa/src/main/java/cn/iocoder/yudao/module/oa/dal/dataobject/file/OaFileFavoriteDO.java
CREATE TABLE IF NOT EXISTS `oa_file_favorite` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `node_id` BIGINT NULL,
  `user_id` BIGINT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_node_id (tenant_id,`node_id`,deleted),
  KEY idx_user_id (tenant_id,`user_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-oa/src/main/java/cn/iocoder/yudao/module/oa/dal/dataobject/file/OaFileNodeDO.java
CREATE TABLE IF NOT EXISTS `oa_file_node` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `parent_id` BIGINT NULL,
  `type` INT NULL,
  `name` VARCHAR(255) NULL,
  `extension` LONGTEXT NULL,
  `category` INT NULL,
  `size` BIGINT NULL,
  `url` LONGTEXT NULL,
  `dept_id` BIGINT NULL,
  `status` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_dept_id (tenant_id,`dept_id`,deleted),
  KEY idx_parent_id (tenant_id,`parent_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-oa/src/main/java/cn/iocoder/yudao/module/oa/dal/dataobject/file/OaFilePermissionDO.java
CREATE TABLE IF NOT EXISTS `oa_file_permission` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `node_id` BIGINT NULL,
  `subject_type` INT NULL,
  `subject_id` BIGINT NULL,
  `level` INT NULL,
  `inherit` BIT(1) NOT NULL DEFAULT b'0',
  `expire_time` DATETIME(3) NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_node_id (tenant_id,`node_id`,deleted),
  KEY idx_subject_id (tenant_id,`subject_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-oa/src/main/java/cn/iocoder/yudao/module/oa/dal/dataobject/leave/OaLeaveApplyDO.java
CREATE TABLE IF NOT EXISTS `oa_leave_apply` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `title` VARCHAR(255) NULL,
  `urgency` INT NULL,
  `type` INT NULL,
  `start_time` DATETIME(3) NULL,
  `end_time` DATETIME(3) NULL,
  `days` INT NULL,
  `reason` LONGTEXT NULL,
  `status` INT NULL,
  `process_instance_id` LONGTEXT NULL,
  `file_urls` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-oa/src/main/java/cn/iocoder/yudao/module/oa/dal/dataobject/mail/OaMailAccountDO.java
CREATE TABLE IF NOT EXISTS `oa_mail_account` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `provider_id` BIGINT NULL,
  `mail` LONGTEXT NULL,
  `username` VARCHAR(255) NULL,
  `password` LONGTEXT NULL,
  `default_status` BIT(1) NOT NULL DEFAULT b'0',
  `status` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_provider_id (tenant_id,`provider_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-oa/src/main/java/cn/iocoder/yudao/module/oa/dal/dataobject/mail/OaMailFolderDO.java
CREATE TABLE IF NOT EXISTS `oa_mail_folder` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `account_id` BIGINT NULL,
  `name` VARCHAR(255) NULL,
  `type` VARCHAR(255) NULL,
  `uid_validity` BIGINT NULL,
  `sync_time` DATETIME(3) NULL,
  `available` BIT(1) NOT NULL DEFAULT b'0',
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_account_id (tenant_id,`account_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-oa/src/main/java/cn/iocoder/yudao/module/oa/dal/dataobject/mail/OaMailMessageDO.java
CREATE TABLE IF NOT EXISTS `oa_mail_message` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `account_id` BIGINT NULL,
  `folder_id` BIGINT NULL,
  `uid_validity` BIGINT NULL,
  `uid` BIGINT NULL,
  `subject` LONGTEXT NULL,
  `content` LONGTEXT NULL,
  `reply_tos` LONGTEXT NULL,
  `attachments` LONGTEXT NULL,
  `sender` LONGTEXT NULL,
  `recipients` LONGTEXT NULL,
  `ccs` LONGTEXT NULL,
  `receive_time` DATETIME(3) NULL,
  `read_status` BIT(1) NOT NULL DEFAULT b'0',
  `has_attach` BIT(1) NOT NULL DEFAULT b'0',
  `size` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_account_id (tenant_id,`account_id`,deleted),
  KEY idx_folder_id (tenant_id,`folder_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-oa/src/main/java/cn/iocoder/yudao/module/oa/dal/dataobject/mail/OaMailProviderDO.java
CREATE TABLE IF NOT EXISTS `oa_mail_provider` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(255) NULL,
  `imap` LONGTEXT NULL,
  `smtp` LONGTEXT NULL,
  `status` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-oa/src/main/java/cn/iocoder/yudao/module/oa/dal/dataobject/meetingroom/OaMeetingRoomBookingDO.java
CREATE TABLE IF NOT EXISTS `oa_meeting_room_booking` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `no` VARCHAR(255) NULL,
  `room_id` BIGINT NULL,
  `title` VARCHAR(255) NULL,
  `start_time` DATETIME(3) NULL,
  `end_time` DATETIME(3) NULL,
  `moderator_user_id` BIGINT NULL,
  `attendee_user_ids` LONGTEXT NULL,
  `reminder_type` INT NULL,
  `reminded` BIT(1) NOT NULL DEFAULT b'0',
  `description` LONGTEXT NULL,
  `dept_id` BIGINT NULL,
  `status` INT NULL,
  `process_instance_id` LONGTEXT NULL,
  `need_approval` BIT(1) NOT NULL DEFAULT b'0',
  `use_status` INT NULL,
  `remark` LONGTEXT NULL,
  `file_urls` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_dept_id (tenant_id,`dept_id`,deleted),
  KEY idx_moderator_user_id (tenant_id,`moderator_user_id`,deleted),
  KEY idx_room_id (tenant_id,`room_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-oa/src/main/java/cn/iocoder/yudao/module/oa/dal/dataobject/meetingroom/OaMeetingRoomDO.java
CREATE TABLE IF NOT EXISTS `oa_meeting_room` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(255) NULL,
  `location` LONGTEXT NULL,
  `type` INT NULL,
  `manager_user_id` BIGINT NULL,
  `status` INT NULL,
  `pic_url` LONGTEXT NULL,
  `seat_count` INT NULL,
  `equipments` LONGTEXT NULL,
  `allow_booking` BIT(1) NOT NULL DEFAULT b'0',
  `need_approval` BIT(1) NOT NULL DEFAULT b'0',
  `booking_scope` INT NULL,
  `booking_user_ids` LONGTEXT NULL,
  `sort` INT NULL,
  `remark` LONGTEXT NULL,
  `file_urls` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_manager_user_id (tenant_id,`manager_user_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-oa/src/main/java/cn/iocoder/yudao/module/oa/dal/dataobject/note/OaNoteCategoryDO.java
CREATE TABLE IF NOT EXISTS `oa_note_category` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `user_id` BIGINT NULL,
  `name` VARCHAR(255) NULL,
  `sort` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_user_id (tenant_id,`user_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-oa/src/main/java/cn/iocoder/yudao/module/oa/dal/dataobject/note/OaNoteDO.java
CREATE TABLE IF NOT EXISTS `oa_note` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `category_id` BIGINT NULL,
  `type` INT NULL,
  `priority` INT NULL,
  `title` VARCHAR(255) NULL,
  `content` LONGTEXT NULL,
  `favorite` BIT(1) NOT NULL DEFAULT b'0',
  `file_urls` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_category_id (tenant_id,`category_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-oa/src/main/java/cn/iocoder/yudao/module/oa/dal/dataobject/note/OaNoteReceiverDO.java
CREATE TABLE IF NOT EXISTS `oa_note_receiver` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `note_id` BIGINT NULL,
  `user_id` BIGINT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_note_id (tenant_id,`note_id`,deleted),
  KEY idx_user_id (tenant_id,`user_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-oa/src/main/java/cn/iocoder/yudao/module/oa/dal/dataobject/officialdoc/OaOfficialDocReceiveDO.java
CREATE TABLE IF NOT EXISTS `oa_official_doc_receive` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `no` VARCHAR(255) NULL,
  `send_id` BIGINT NULL,
  `receive_type` INT NULL,
  `title` VARCHAR(255) NULL,
  `document_no` VARCHAR(255) NULL,
  `secrecy_level` INT NULL,
  `urgency_level` INT NULL,
  `receive_time` DATETIME(3) NULL,
  `receive_dept_id` BIGINT NULL,
  `handler_user_id` BIGINT NULL,
  `instruction` LONGTEXT NULL,
  `result` LONGTEXT NULL,
  `deadline_time` DATETIME(3) NULL,
  `summary` LONGTEXT NULL,
  `remark` LONGTEXT NULL,
  `file_urls` LONGTEXT NULL,
  `formal_file_url` LONGTEXT NULL,
  `handle_status` INT NULL,
  `status` INT NULL,
  `process_instance_id` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_handler_user_id (tenant_id,`handler_user_id`,deleted),
  KEY idx_receive_dept_id (tenant_id,`receive_dept_id`,deleted),
  KEY idx_send_id (tenant_id,`send_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-oa/src/main/java/cn/iocoder/yudao/module/oa/dal/dataobject/officialdoc/OaOfficialDocSendDO.java
CREATE TABLE IF NOT EXISTS `oa_official_doc_send` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `no` VARCHAR(255) NULL,
  `template_id` BIGINT NULL,
  `title` VARCHAR(255) NULL,
  `no_prefix` LONGTEXT NULL,
  `year` INT NULL,
  `sequence` INT NULL,
  `document_no` VARCHAR(255) NULL,
  `secrecy_level` INT NULL,
  `urgency_level` INT NULL,
  `disclosure_type` INT NULL,
  `issue_time` DATETIME(3) NULL,
  `send_dept_id` BIGINT NULL,
  `main_dept_ids` LONGTEXT NULL,
  `copy_dept_ids` LONGTEXT NULL,
  `signer_user_id` BIGINT NULL,
  `content` LONGTEXT NULL,
  `file_urls` LONGTEXT NULL,
  `formal_file_url` LONGTEXT NULL,
  `remark` LONGTEXT NULL,
  `status` INT NULL,
  `process_instance_id` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_send_dept_id (tenant_id,`send_dept_id`,deleted),
  KEY idx_signer_user_id (tenant_id,`signer_user_id`,deleted),
  KEY idx_template_id (tenant_id,`template_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-oa/src/main/java/cn/iocoder/yudao/module/oa/dal/dataobject/officialdoc/OaOfficialDocTemplateDO.java
CREATE TABLE IF NOT EXISTS `oa_official_doc_template` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(255) NULL,
  `authority_name` VARCHAR(255) NULL,
  `font_size` INT NULL,
  `no_prefix` LONGTEXT NULL,
  `seal_pic_url` LONGTEXT NULL,
  `separator_type` INT NULL,
  `status` INT NULL,
  `sort` INT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-oa/src/main/java/cn/iocoder/yudao/module/oa/dal/dataobject/overtime/OaOvertimeApplyDO.java
CREATE TABLE IF NOT EXISTS `oa_overtime_apply` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `title` VARCHAR(255) NULL,
  `urgency` INT NULL,
  `type` INT NULL,
  `start_time` DATETIME(3) NULL,
  `end_time` DATETIME(3) NULL,
  `days` DECIMAL(24,6) NULL,
  `reason` LONGTEXT NULL,
  `status` INT NULL,
  `process_instance_id` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-oa/src/main/java/cn/iocoder/yudao/module/oa/dal/dataobject/plan/OaPlanDO.java
CREATE TABLE IF NOT EXISTS `oa_plan` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `type` INT NULL,
  `status` INT NULL,
  `title` VARCHAR(255) NULL,
  `label` LONGTEXT NULL,
  `content` LONGTEXT NULL,
  `summary` LONGTEXT NULL,
  `comment` LONGTEXT NULL,
  `start_time` DATETIME(3) NULL,
  `end_time` DATETIME(3) NULL,
  `file_urls` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-oa/src/main/java/cn/iocoder/yudao/module/oa/dal/dataobject/regular/OaRegularApplyDO.java
CREATE TABLE IF NOT EXISTS `oa_regular_apply` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `title` VARCHAR(255) NULL,
  `urgency` INT NULL,
  `start_time` DATETIME(3) NULL,
  `end_time` DATETIME(3) NULL,
  `days` INT NULL,
  `experience` LONGTEXT NULL,
  `understanding` LONGTEXT NULL,
  `growth` LONGTEXT NULL,
  `deficiency` LONGTEXT NULL,
  `improvement` LONGTEXT NULL,
  `suggestion` LONGTEXT NULL,
  `status` INT NULL,
  `process_instance_id` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-oa/src/main/java/cn/iocoder/yudao/module/oa/dal/dataobject/reimbursement/OaReimbursementDO.java
CREATE TABLE IF NOT EXISTS `oa_reimbursement` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `title` VARCHAR(255) NULL,
  `urgency` INT NULL,
  `reason` LONGTEXT NULL,
  `witness_user_id` BIGINT NULL,
  `customer_name` VARCHAR(255) NULL,
  `payment_method` INT NULL,
  `invoice_count` INT NULL,
  `total_price` DECIMAL(24,6) NULL,
  `status` INT NULL,
  `process_instance_id` LONGTEXT NULL,
  `items` LONGTEXT NULL,
  `file_urls` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_witness_user_id (tenant_id,`witness_user_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-oa/src/main/java/cn/iocoder/yudao/module/oa/dal/dataobject/resign/OaResignApplyDO.java
CREATE TABLE IF NOT EXISTS `oa_resign_apply` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `title` VARCHAR(255) NULL,
  `urgency` INT NULL,
  `reason` LONGTEXT NULL,
  `handover_user_id` BIGINT NULL,
  `unfinished_work` LONGTEXT NULL,
  `has_pending_reimbursement` BIT(1) NOT NULL DEFAULT b'0',
  `suggestion` LONGTEXT NULL,
  `status` INT NULL,
  `process_instance_id` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_handover_user_id (tenant_id,`handover_user_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-oa/src/main/java/cn/iocoder/yudao/module/oa/dal/dataobject/schedule/OaScheduleDO.java
CREATE TABLE IF NOT EXISTS `oa_schedule` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `type` INT NULL,
  `priority` INT NULL,
  `title` VARCHAR(255) NULL,
  `description` LONGTEXT NULL,
  `start_time` DATETIME(3) NULL,
  `end_time` DATETIME(3) NULL,
  `remind` BIT(1) NOT NULL DEFAULT b'0',
  `reminded` BIT(1) NOT NULL DEFAULT b'0',
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-oa/src/main/java/cn/iocoder/yudao/module/oa/dal/dataobject/schedule/OaScheduleParticipantDO.java
CREATE TABLE IF NOT EXISTS `oa_schedule_participant` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `schedule_id` BIGINT NULL,
  `user_id` BIGINT NULL,
  `read_status` BIT(1) NOT NULL DEFAULT b'0',
  `read_time` DATETIME(3) NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_schedule_id (tenant_id,`schedule_id`,deleted),
  KEY idx_user_id (tenant_id,`user_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-oa/src/main/java/cn/iocoder/yudao/module/oa/dal/dataobject/seal/OaSealApplyDO.java
CREATE TABLE IF NOT EXISTS `oa_seal_apply` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `no` VARCHAR(255) NULL,
  `user_id` BIGINT NULL,
  `dept_id` BIGINT NULL,
  `seal_id` BIGINT NULL,
  `seal_no` VARCHAR(255) NULL,
  `seal_name` VARCHAR(255) NULL,
  `seal_type` INT NULL,
  `keeper_dept_id` BIGINT NULL,
  `keeper_user_id` BIGINT NULL,
  `reason` LONGTEXT NULL,
  `type` INT NULL,
  `mode` INT NULL,
  `document_title` LONGTEXT NULL,
  `document_type` LONGTEXT NULL,
  `document_count` INT NULL,
  `contract_price` DECIMAL(24,6) NULL,
  `contract_party` LONGTEXT NULL,
  `expected_use_time` DATETIME(3) NULL,
  `actual_use_time` DATETIME(3) NULL,
  `expected_return_time` DATETIME(3) NULL,
  `actual_return_time` DATETIME(3) NULL,
  `use_status` INT NULL,
  `status` INT NULL,
  `process_instance_id` LONGTEXT NULL,
  `urgent` BIT(1) NOT NULL DEFAULT b'0',
  `remark` LONGTEXT NULL,
  `file_urls` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_dept_id (tenant_id,`dept_id`,deleted),
  KEY idx_keeper_dept_id (tenant_id,`keeper_dept_id`,deleted),
  KEY idx_keeper_user_id (tenant_id,`keeper_user_id`,deleted),
  KEY idx_seal_id (tenant_id,`seal_id`,deleted),
  KEY idx_user_id (tenant_id,`user_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-oa/src/main/java/cn/iocoder/yudao/module/oa/dal/dataobject/seal/OaSealDO.java
CREATE TABLE IF NOT EXISTS `oa_seal` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `dept_id` BIGINT NULL,
  `no` VARCHAR(255) NULL,
  `name` VARCHAR(255) NULL,
  `type` INT NULL,
  `category` INT NULL,
  `keeper_user_id` BIGINT NULL,
  `keeper_dept_id` BIGINT NULL,
  `status` INT NULL,
  `purchase_time` DATETIME(3) NULL,
  `enable_time` DATETIME(3) NULL,
  `disable_time` DATETIME(3) NULL,
  `pic_url` LONGTEXT NULL,
  `sort` INT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_dept_id (tenant_id,`dept_id`,deleted),
  KEY idx_keeper_dept_id (tenant_id,`keeper_dept_id`,deleted),
  KEY idx_keeper_user_id (tenant_id,`keeper_user_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-oa/src/main/java/cn/iocoder/yudao/module/oa/dal/dataobject/supply/OaSupplyApplyDO.java
CREATE TABLE IF NOT EXISTS `oa_supply_apply` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `no` VARCHAR(255) NULL,
  `dept_id` BIGINT NULL,
  `apply_time` DATETIME(3) NULL,
  `use_type` INT NULL,
  `pickup_method` INT NULL,
  `reason` LONGTEXT NULL,
  `status` INT NULL,
  `process_instance_id` LONGTEXT NULL,
  `file_urls` LONGTEXT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_dept_id (tenant_id,`dept_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-oa/src/main/java/cn/iocoder/yudao/module/oa/dal/dataobject/supply/OaSupplyApplyItemDO.java
CREATE TABLE IF NOT EXISTS `oa_supply_apply_item` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `apply_id` BIGINT NULL,
  `item_id` BIGINT NULL,
  `item_name` VARCHAR(255) NULL,
  `model` VARCHAR(255) NULL,
  `unit` LONGTEXT NULL,
  `manage_type` INT NULL,
  `apply_quantity` INT NULL,
  `issued_quantity` INT NULL,
  `returned_quantity` INT NULL,
  `status` INT NULL,
  `issue_user_id` BIGINT NULL,
  `issue_time` DATETIME(3) NULL,
  `issue_remark` LONGTEXT NULL,
  `return_remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_apply_id (tenant_id,`apply_id`,deleted),
  KEY idx_issue_user_id (tenant_id,`issue_user_id`,deleted),
  KEY idx_item_id (tenant_id,`item_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-oa/src/main/java/cn/iocoder/yudao/module/oa/dal/dataobject/supply/OaSupplyItemDO.java
CREATE TABLE IF NOT EXISTS `oa_supply_item` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `dept_id` BIGINT NULL,
  `name` VARCHAR(255) NULL,
  `no` VARCHAR(255) NULL,
  `category` INT NULL,
  `manage_type` INT NULL,
  `model` VARCHAR(255) NULL,
  `unit` LONGTEXT NULL,
  `reference_price` DECIMAL(24,6) NULL,
  `stock_quantity` INT NULL,
  `min_stock_quantity` INT NULL,
  `pic_url` LONGTEXT NULL,
  `status` INT NULL,
  `sort` INT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_dept_id (tenant_id,`dept_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-oa/src/main/java/cn/iocoder/yudao/module/oa/dal/dataobject/task/OaTaskDO.java
CREATE TABLE IF NOT EXISTS `oa_task` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `type` INT NULL,
  `status` INT NULL,
  `title` VARCHAR(255) NULL,
  `description` LONGTEXT NULL,
  `comment` LONGTEXT NULL,
  `start_time` DATETIME(3) NULL,
  `end_time` DATETIME(3) NULL,
  `publish_time` DATETIME(3) NULL,
  `top` BIT(1) NOT NULL DEFAULT b'0',
  `canceled` BIT(1) NOT NULL DEFAULT b'0',
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-oa/src/main/java/cn/iocoder/yudao/module/oa/dal/dataobject/task/OaTaskLogDO.java
CREATE TABLE IF NOT EXISTS `oa_task_log` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `task_id` BIGINT NULL,
  `user_id` BIGINT NULL,
  `status` INT NULL,
  `content` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_task_id (tenant_id,`task_id`,deleted),
  KEY idx_user_id (tenant_id,`user_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-oa/src/main/java/cn/iocoder/yudao/module/oa/dal/dataobject/task/OaTaskReceiverDO.java
CREATE TABLE IF NOT EXISTS `oa_task_receiver` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `task_id` BIGINT NULL,
  `user_id` BIGINT NULL,
  `status` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_task_id (tenant_id,`task_id`,deleted),
  KEY idx_user_id (tenant_id,`user_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-oa/src/main/java/cn/iocoder/yudao/module/oa/dal/dataobject/travel/OaTravelApplyDO.java
CREATE TABLE IF NOT EXISTS `oa_travel_apply` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `no` VARCHAR(255) NULL,
  `dept_id` BIGINT NULL,
  `reason` LONGTEXT NULL,
  `start_time` DATETIME(3) NULL,
  `end_time` DATETIME(3) NULL,
  `days` INT NULL,
  `companion` LONGTEXT NULL,
  `estimated_price` DECIMAL(24,6) NULL,
  `reimburse_status` BIT(1) NOT NULL DEFAULT b'0',
  `status` INT NULL,
  `process_instance_id` LONGTEXT NULL,
  `remark` LONGTEXT NULL,
  `items` LONGTEXT NULL,
  `file_urls` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_dept_id (tenant_id,`dept_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-oa/src/main/java/cn/iocoder/yudao/module/oa/dal/dataobject/travel/OaTravelReimbursementDO.java
CREATE TABLE IF NOT EXISTS `oa_travel_reimbursement` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `no` VARCHAR(255) NULL,
  `dept_id` BIGINT NULL,
  `travel_apply_id` BIGINT NULL,
  `reason` LONGTEXT NULL,
  `start_time` DATETIME(3) NULL,
  `end_time` DATETIME(3) NULL,
  `days` INT NULL,
  `total_price` DECIMAL(24,6) NULL,
  `pay_status` BIT(1) NOT NULL DEFAULT b'0',
  `status` INT NULL,
  `process_instance_id` LONGTEXT NULL,
  `remark` LONGTEXT NULL,
  `items` LONGTEXT NULL,
  `file_urls` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_dept_id (tenant_id,`dept_id`,deleted),
  KEY idx_travel_apply_id (tenant_id,`travel_apply_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-oa/src/main/java/cn/iocoder/yudao/module/oa/dal/dataobject/vehicle/OaVehicleApplyDO.java
CREATE TABLE IF NOT EXISTS `oa_vehicle_apply` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `no` VARCHAR(255) NULL,
  `vehicle_id` BIGINT NULL,
  `vehicle_no` VARCHAR(255) NULL,
  `user_id` BIGINT NULL,
  `dept_id` BIGINT NULL,
  `start_time` DATETIME(3) NULL,
  `end_time` DATETIME(3) NULL,
  `start_location` LONGTEXT NULL,
  `end_location` LONGTEXT NULL,
  `reason` LONGTEXT NULL,
  `passenger` LONGTEXT NULL,
  `status` INT NULL,
  `return_status` INT NULL,
  `process_instance_id` LONGTEXT NULL,
  `remark` LONGTEXT NULL,
  `file_urls` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_dept_id (tenant_id,`dept_id`,deleted),
  KEY idx_user_id (tenant_id,`user_id`,deleted),
  KEY idx_vehicle_id (tenant_id,`vehicle_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-oa/src/main/java/cn/iocoder/yudao/module/oa/dal/dataobject/vehicle/OaVehicleDO.java
CREATE TABLE IF NOT EXISTS `oa_vehicle` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `no` VARCHAR(255) NULL,
  `name` VARCHAR(255) NULL,
  `dept_id` BIGINT NULL,
  `type` VARCHAR(255) NULL,
  `category` LONGTEXT NULL,
  `brand_model` LONGTEXT NULL,
  `seat_count` INT NULL,
  `bare_price` DECIMAL(24,6) NULL,
  `compulsory_insurance_expire_time` DATETIME(3) NULL,
  `commercial_insurance_expire_time` DATETIME(3) NULL,
  `inspection_expire_time` DATETIME(3) NULL,
  `pic_url` LONGTEXT NULL,
  `status` INT NULL,
  `sort` INT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_dept_id (tenant_id,`dept_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-oa/src/main/java/cn/iocoder/yudao/module/oa/dal/dataobject/vehicle/OaVehicleReturnDO.java
CREATE TABLE IF NOT EXISTS `oa_vehicle_return` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `no` VARCHAR(255) NULL,
  `apply_id` BIGINT NULL,
  `vehicle_id` BIGINT NULL,
  `user_id` BIGINT NULL,
  `dept_id` BIGINT NULL,
  `actual_start_time` DATETIME(3) NULL,
  `start_location` LONGTEXT NULL,
  `reason` LONGTEXT NULL,
  `passenger` LONGTEXT NULL,
  `actual_return_time` DATETIME(3) NULL,
  `return_location` LONGTEXT NULL,
  `status` INT NULL,
  `process_instance_id` LONGTEXT NULL,
  `remark` LONGTEXT NULL,
  `file_urls` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_apply_id (tenant_id,`apply_id`,deleted),
  KEY idx_dept_id (tenant_id,`dept_id`,deleted),
  KEY idx_user_id (tenant_id,`user_id`,deleted),
  KEY idx_vehicle_id (tenant_id,`vehicle_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-oa/src/main/java/cn/iocoder/yudao/module/oa/dal/dataobject/workreport/OaWorkReportDO.java
CREATE TABLE IF NOT EXISTS `oa_work_report` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `no` VARCHAR(255) NULL,
  `type` INT NULL,
  `status` INT NULL,
  `dept_id` BIGINT NULL,
  `start_time` DATETIME(3) NULL,
  `end_time` DATETIME(3) NULL,
  `title` VARCHAR(255) NULL,
  `summary` LONGTEXT NULL,
  `plan` LONGTEXT NULL,
  `problem` LONGTEXT NULL,
  `work_items` LONGTEXT NULL,
  `plan_items` LONGTEXT NULL,
  `file_urls` LONGTEXT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_dept_id (tenant_id,`dept_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-pms/src/main/java/cn/iocoder/yudao/module/pms/dal/dataobject/kb/content/PmsKnowledgeContentPermissionDO.java
CREATE TABLE IF NOT EXISTS `pms_knowledge_content_permission` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `library_id` BIGINT NULL,
  `open_status` BIT(1) NOT NULL DEFAULT b'0',
  `open_level` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_library_id (tenant_id,`library_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-pms/src/main/java/cn/iocoder/yudao/module/pms/dal/dataobject/kb/content/PmsKnowledgeContentPermissionMemberDO.java
CREATE TABLE IF NOT EXISTS `pms_knowledge_content_permission_member` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `permission_id` BIGINT NULL,
  `user_id` BIGINT NULL,
  `dept_id` BIGINT NULL,
  `level` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_dept_id (tenant_id,`dept_id`,deleted),
  KEY idx_permission_id (tenant_id,`permission_id`,deleted),
  KEY idx_user_id (tenant_id,`user_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-pms/src/main/java/cn/iocoder/yudao/module/pms/dal/dataobject/kb/content/PmsKnowledgeDocumentDO.java
CREATE TABLE IF NOT EXISTS `pms_knowledge_document` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `library_id` BIGINT NULL,
  `permission_id` BIGINT NULL,
  `folder_id` BIGINT NULL,
  `parent_id` BIGINT NULL,
  `title` VARCHAR(255) NULL,
  `content` LONGTEXT NULL,
  `type` INT NULL,
  `file_type` LONGTEXT NULL,
  `file_size` BIGINT NULL,
  `status` INT NULL,
  `label_ids` LONGTEXT NULL,
  `delete_user_id` BIGINT NULL,
  `delete_time` DATETIME(3) NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_delete_user_id (tenant_id,`delete_user_id`,deleted),
  KEY idx_folder_id (tenant_id,`folder_id`,deleted),
  KEY idx_library_id (tenant_id,`library_id`,deleted),
  KEY idx_parent_id (tenant_id,`parent_id`,deleted),
  KEY idx_permission_id (tenant_id,`permission_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-pms/src/main/java/cn/iocoder/yudao/module/pms/dal/dataobject/kb/content/PmsKnowledgeDocumentLabelDO.java
CREATE TABLE IF NOT EXISTS `pms_knowledge_document_label` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(255) NULL,
  `color` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-pms/src/main/java/cn/iocoder/yudao/module/pms/dal/dataobject/kb/content/PmsKnowledgeFolderDO.java
CREATE TABLE IF NOT EXISTS `pms_knowledge_folder` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `library_id` BIGINT NULL,
  `permission_id` BIGINT NULL,
  `parent_id` BIGINT NULL,
  `title` VARCHAR(255) NULL,
  `status` INT NULL,
  `delete_user_id` BIGINT NULL,
  `delete_time` DATETIME(3) NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_delete_user_id (tenant_id,`delete_user_id`,deleted),
  KEY idx_library_id (tenant_id,`library_id`,deleted),
  KEY idx_parent_id (tenant_id,`parent_id`,deleted),
  KEY idx_permission_id (tenant_id,`permission_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-pms/src/main/java/cn/iocoder/yudao/module/pms/dal/dataobject/kb/interaction/PmsKnowledgeDocumentCommentDO.java
CREATE TABLE IF NOT EXISTS `pms_knowledge_document_comment` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `document_id` BIGINT NULL,
  `user_id` BIGINT NULL,
  `main_id` BIGINT NULL,
  `reply_user_id` BIGINT NULL,
  `content` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_document_id (tenant_id,`document_id`,deleted),
  KEY idx_main_id (tenant_id,`main_id`,deleted),
  KEY idx_reply_user_id (tenant_id,`reply_user_id`,deleted),
  KEY idx_user_id (tenant_id,`user_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-pms/src/main/java/cn/iocoder/yudao/module/pms/dal/dataobject/kb/interaction/PmsKnowledgeDocumentLikeDO.java
CREATE TABLE IF NOT EXISTS `pms_knowledge_document_like` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `document_id` BIGINT NULL,
  `user_id` BIGINT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_document_id (tenant_id,`document_id`,deleted),
  KEY idx_user_id (tenant_id,`user_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-pms/src/main/java/cn/iocoder/yudao/module/pms/dal/dataobject/kb/interaction/PmsKnowledgeDocumentShareDO.java
CREATE TABLE IF NOT EXISTS `pms_knowledge_document_share` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `document_id` BIGINT NULL,
  `share_user_ids` LONGTEXT NULL,
  `token` LONGTEXT NULL,
  `status` INT NULL,
  `close_user_id` BIGINT NULL,
  `close_time` DATETIME(3) NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_close_user_id (tenant_id,`close_user_id`,deleted),
  KEY idx_document_id (tenant_id,`document_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-pms/src/main/java/cn/iocoder/yudao/module/pms/dal/dataobject/kb/interaction/PmsKnowledgeFavoriteDO.java
CREATE TABLE IF NOT EXISTS `pms_knowledge_favorite` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `library_id` BIGINT NULL,
  `type` INT NULL,
  `entity_id` BIGINT NULL,
  `user_id` BIGINT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_entity_id (tenant_id,`entity_id`,deleted),
  KEY idx_library_id (tenant_id,`library_id`,deleted),
  KEY idx_user_id (tenant_id,`user_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-pms/src/main/java/cn/iocoder/yudao/module/pms/dal/dataobject/kb/interaction/PmsKnowledgeViewRecordDO.java
CREATE TABLE IF NOT EXISTS `pms_knowledge_view_record` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `library_id` BIGINT NULL,
  `type` INT NULL,
  `entity_id` BIGINT NULL,
  `user_id` BIGINT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_entity_id (tenant_id,`entity_id`,deleted),
  KEY idx_library_id (tenant_id,`library_id`,deleted),
  KEY idx_user_id (tenant_id,`user_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-pms/src/main/java/cn/iocoder/yudao/module/pms/dal/dataobject/kb/library/PmsKnowledgeGroupDO.java
CREATE TABLE IF NOT EXISTS `pms_knowledge_group` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `user_id` BIGINT NULL,
  `name` VARCHAR(255) NULL,
  `sort` INT NULL,
  `type` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_user_id (tenant_id,`user_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-pms/src/main/java/cn/iocoder/yudao/module/pms/dal/dataobject/kb/library/PmsKnowledgeGroupRelationDO.java
CREATE TABLE IF NOT EXISTS `pms_knowledge_group_relation` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `user_id` BIGINT NULL,
  `group_id` BIGINT NULL,
  `library_id` BIGINT NULL,
  `sort` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_group_id (tenant_id,`group_id`,deleted),
  KEY idx_library_id (tenant_id,`library_id`,deleted),
  KEY idx_user_id (tenant_id,`user_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-pms/src/main/java/cn/iocoder/yudao/module/pms/dal/dataobject/kb/library/PmsKnowledgeLibraryDO.java
CREATE TABLE IF NOT EXISTS `pms_knowledge_library` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(255) NULL,
  `description` LONGTEXT NULL,
  `open_status` BIT(1) NOT NULL DEFAULT b'0',
  `cover_url` LONGTEXT NULL,
  `status` INT NULL,
  `delete_user_id` BIGINT NULL,
  `delete_time` DATETIME(3) NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_delete_user_id (tenant_id,`delete_user_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-pms/src/main/java/cn/iocoder/yudao/module/pms/dal/dataobject/kb/library/PmsKnowledgeLibraryMemberDO.java
CREATE TABLE IF NOT EXISTS `pms_knowledge_library_member` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `library_id` BIGINT NULL,
  `user_id` BIGINT NULL,
  `dept_id` BIGINT NULL,
  `level` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_dept_id (tenant_id,`dept_id`,deleted),
  KEY idx_library_id (tenant_id,`library_id`,deleted),
  KEY idx_user_id (tenant_id,`user_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-pms/src/main/java/cn/iocoder/yudao/module/pms/dal/dataobject/kb/library/PmsKnowledgeLibraryTemplateDO.java
CREATE TABLE IF NOT EXISTS `pms_knowledge_library_template` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(255) NULL,
  `description` LONGTEXT NULL,
  `cover_url` LONGTEXT NULL,
  `status` INT NULL,
  `sort` INT NULL,
  `documents` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-pms/src/main/java/cn/iocoder/yudao/module/pms/dal/dataobject/kb/recycle/PmsKnowledgeRecycleRecordDO.java
CREATE TABLE IF NOT EXISTS `pms_knowledge_recycle_record` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `library_id` BIGINT NULL,
  `type` INT NULL,
  `entity_id` BIGINT NULL,
  `name` VARCHAR(255) NULL,
  `delete_user_id` BIGINT NULL,
  `delete_time` DATETIME(3) NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_delete_user_id (tenant_id,`delete_user_id`,deleted),
  KEY idx_entity_id (tenant_id,`entity_id`,deleted),
  KEY idx_library_id (tenant_id,`library_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-pms/src/main/java/cn/iocoder/yudao/module/pms/dal/dataobject/pm/iteration/PmsIterationDO.java
CREATE TABLE IF NOT EXISTS `pms_iteration` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `project_id` BIGINT NULL,
  `name` VARCHAR(255) NULL,
  `owner_user_id` BIGINT NULL,
  `status` INT NULL,
  `start_time` DATETIME(3) NULL,
  `end_time` DATETIME(3) NULL,
  `finish_time` DATETIME(3) NULL,
  `target` LONGTEXT NULL,
  `description` LONGTEXT NULL,
  `sort` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_owner_user_id (tenant_id,`owner_user_id`,deleted),
  KEY idx_project_id (tenant_id,`project_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-pms/src/main/java/cn/iocoder/yudao/module/pms/dal/dataobject/pm/project/PmsProjectAnnouncementDO.java
CREATE TABLE IF NOT EXISTS `pms_project_announcement` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `project_id` BIGINT NULL,
  `content` LONGTEXT NULL,
  `file_urls` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_project_id (tenant_id,`project_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-pms/src/main/java/cn/iocoder/yudao/module/pms/dal/dataobject/pm/project/PmsProjectDO.java
CREATE TABLE IF NOT EXISTS `pms_project` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(255) NULL,
  `status` INT NULL,
  `type` INT NULL,
  `level` INT NULL,
  `description` LONGTEXT NULL,
  `open_status` BIT(1) NOT NULL DEFAULT b'0',
  `icon` LONGTEXT NULL,
  `sort` INT NULL,
  `start_time` DATETIME(3) NULL,
  `end_time` DATETIME(3) NULL,
  `archive_time` DATETIME(3) NULL,
  `recycle_time` DATETIME(3) NULL,
  `access_time` DATETIME(3) NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-pms/src/main/java/cn/iocoder/yudao/module/pms/dal/dataobject/pm/project/PmsProjectFavoriteDO.java
CREATE TABLE IF NOT EXISTS `pms_project_favorite` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `project_id` BIGINT NULL,
  `user_id` BIGINT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_project_id (tenant_id,`project_id`,deleted),
  KEY idx_user_id (tenant_id,`user_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-pms/src/main/java/cn/iocoder/yudao/module/pms/dal/dataobject/pm/project/PmsProjectGroupDO.java
CREATE TABLE IF NOT EXISTS `pms_project_group` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `user_id` BIGINT NULL,
  `name` VARCHAR(255) NULL,
  `sort` INT NULL,
  `type` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_user_id (tenant_id,`user_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-pms/src/main/java/cn/iocoder/yudao/module/pms/dal/dataobject/pm/project/PmsProjectGroupRelationDO.java
CREATE TABLE IF NOT EXISTS `pms_project_group_relation` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `user_id` BIGINT NULL,
  `group_id` BIGINT NULL,
  `project_id` BIGINT NULL,
  `sort` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_group_id (tenant_id,`group_id`,deleted),
  KEY idx_project_id (tenant_id,`project_id`,deleted),
  KEY idx_user_id (tenant_id,`user_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-pms/src/main/java/cn/iocoder/yudao/module/pms/dal/dataobject/pm/project/PmsProjectMemberDO.java
CREATE TABLE IF NOT EXISTS `pms_project_member` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `project_id` BIGINT NULL,
  `user_id` BIGINT NULL,
  `level` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_project_id (tenant_id,`project_id`,deleted),
  KEY idx_user_id (tenant_id,`user_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-pms/src/main/java/cn/iocoder/yudao/module/pms/dal/dataobject/pm/project/PmsProjectTemplateDO.java
CREATE TABLE IF NOT EXISTS `pms_project_template` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(255) NULL,
  `description` LONGTEXT NULL,
  `project_type` INT NULL,
  `status` INT NULL,
  `sort` INT NULL,
  `item_types` LONGTEXT NULL,
  `statuses` LONGTEXT NULL,
  `boards` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-pms/src/main/java/cn/iocoder/yudao/module/pms/dal/dataobject/pm/workitem/PmsWorkItemActivityDO.java
CREATE TABLE IF NOT EXISTS `pms_work_item_activity` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `project_id` BIGINT NULL,
  `work_item_id` BIGINT NULL,
  `operator_user_id` BIGINT NULL,
  `content` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_operator_user_id (tenant_id,`operator_user_id`,deleted),
  KEY idx_project_id (tenant_id,`project_id`,deleted),
  KEY idx_work_item_id (tenant_id,`work_item_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-pms/src/main/java/cn/iocoder/yudao/module/pms/dal/dataobject/pm/workitem/PmsWorkItemBoardDO.java
CREATE TABLE IF NOT EXISTS `pms_work_item_board` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `project_id` BIGINT NULL,
  `work_item_type` INT NULL,
  `name` VARCHAR(255) NULL,
  `sort` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_project_id (tenant_id,`project_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-pms/src/main/java/cn/iocoder/yudao/module/pms/dal/dataobject/pm/workitem/PmsWorkItemCommentDO.java
CREATE TABLE IF NOT EXISTS `pms_work_item_comment` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `work_item_id` BIGINT NULL,
  `user_id` BIGINT NULL,
  `main_id` BIGINT NULL,
  `reply_user_id` BIGINT NULL,
  `content` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_main_id (tenant_id,`main_id`,deleted),
  KEY idx_reply_user_id (tenant_id,`reply_user_id`,deleted),
  KEY idx_user_id (tenant_id,`user_id`,deleted),
  KEY idx_work_item_id (tenant_id,`work_item_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-pms/src/main/java/cn/iocoder/yudao/module/pms/dal/dataobject/pm/workitem/PmsWorkItemDO.java
CREATE TABLE IF NOT EXISTS `pms_work_item` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `project_id` BIGINT NULL,
  `type` INT NULL,
  `serial_number` INT NULL,
  `name` VARCHAR(255) NULL,
  `description` LONGTEXT NULL,
  `priority` INT NULL,
  `assignee_user_id` BIGINT NULL,
  `status_id` BIGINT NULL,
  `status` INT NULL,
  `lifecycle_status` INT NULL,
  `archive_time` DATETIME(3) NULL,
  `recycle_time` DATETIME(3) NULL,
  `iteration_id` BIGINT NULL,
  `parent_id` BIGINT NULL,
  `related_requirement_id` BIGINT NULL,
  `defect_type` INT NULL,
  `start_time` DATETIME(3) NULL,
  `end_time` DATETIME(3) NULL,
  `estimated_hours` INT NULL,
  `progress` INT NULL,
  `file_urls` LONGTEXT NULL,
  `label_ids` LONGTEXT NULL,
  `sort` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_assignee_user_id (tenant_id,`assignee_user_id`,deleted),
  KEY idx_iteration_id (tenant_id,`iteration_id`,deleted),
  KEY idx_parent_id (tenant_id,`parent_id`,deleted),
  KEY idx_project_id (tenant_id,`project_id`,deleted),
  KEY idx_related_requirement_id (tenant_id,`related_requirement_id`,deleted),
  KEY idx_status_id (tenant_id,`status_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-pms/src/main/java/cn/iocoder/yudao/module/pms/dal/dataobject/pm/workitem/PmsWorkItemLabelDO.java
CREATE TABLE IF NOT EXISTS `pms_work_item_label` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(255) NULL,
  `color` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-pms/src/main/java/cn/iocoder/yudao/module/pms/dal/dataobject/pm/workitem/PmsWorkItemMemberDO.java
CREATE TABLE IF NOT EXISTS `pms_work_item_member` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `project_id` BIGINT NULL,
  `work_item_id` BIGINT NULL,
  `user_id` BIGINT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_project_id (tenant_id,`project_id`,deleted),
  KEY idx_user_id (tenant_id,`user_id`,deleted),
  KEY idx_work_item_id (tenant_id,`work_item_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-pms/src/main/java/cn/iocoder/yudao/module/pms/dal/dataobject/pm/workitem/PmsWorkItemStatusDO.java
CREATE TABLE IF NOT EXISTS `pms_work_item_status` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `project_id` BIGINT NULL,
  `work_item_type` INT NULL,
  `name` VARCHAR(255) NULL,
  `status_type` INT NULL,
  `description` LONGTEXT NULL,
  `board_name` VARCHAR(255) NULL,
  `system_code` VARCHAR(255) NULL,
  `default_status` BIT(1) NOT NULL DEFAULT b'0',
  `sort` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_project_id (tenant_id,`project_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-pms/src/main/java/cn/iocoder/yudao/module/pms/dal/dataobject/pm/workitem/PmsWorkItemUserSortDO.java
CREATE TABLE IF NOT EXISTS `pms_work_item_user_sort` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `project_id` BIGINT NULL,
  `work_item_id` BIGINT NULL,
  `user_id` BIGINT NULL,
  `sort` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_project_id (tenant_id,`project_id`,deleted),
  KEY idx_user_id (tenant_id,`user_id`,deleted),
  KEY idx_work_item_id (tenant_id,`work_item_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-pms/src/main/java/cn/iocoder/yudao/module/pms/dal/dataobject/pm/workitem/PmsWorkItemWorkLogDO.java
CREATE TABLE IF NOT EXISTS `pms_work_item_work_log` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `project_id` BIGINT NULL,
  `work_item_id` BIGINT NULL,
  `actual_hours` INT NULL,
  `remaining_hours` INT NULL,
  `description` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_project_id (tenant_id,`project_id`,deleted),
  KEY idx_work_item_id (tenant_id,`work_item_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-report/src/main/java/cn/iocoder/yudao/module/report/dal/dataobject/goview/GoViewProjectDO.java
CREATE TABLE IF NOT EXISTS `report_go_view_project` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(255) NULL,
  `pic_url` LONGTEXT NULL,
  `content` LONGTEXT NULL,
  `status` INT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-hrm/src/main/java/cn/iocoder/yudao/module/hrm/dal/dataobject/attendance/config/HrmAttendanceGroupDO.java
CREATE TABLE IF NOT EXISTS `hrm_attendance_group` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(255) NULL,
  `dept_ids` LONGTEXT NULL,
  `employee_ids` LONGTEXT NULL,
  `open_wifi_card` BIT(1) NOT NULL DEFAULT b'0',
  `open_point_card` BIT(1) NOT NULL DEFAULT b'0',
  `shifts` LONGTEXT NULL,
  `rest` BIT(1) NOT NULL DEFAULT b'0',
  `special_dates` LONGTEXT NULL,
  `points` LONGTEXT NULL,
  `wifis` LONGTEXT NULL,
  `deduct_rule` LONGTEXT NULL,
  `default_status` BIT(1) NOT NULL DEFAULT b'0',
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-hrm/src/main/java/cn/iocoder/yudao/module/hrm/dal/dataobject/attendance/config/HrmAttendanceHolidayDO.java
CREATE TABLE IF NOT EXISTS `hrm_attendance_holiday` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `date` DATETIME(3) NULL,
  `type` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-hrm/src/main/java/cn/iocoder/yudao/module/hrm/dal/dataobject/attendance/record/HrmAttendanceClockDO.java
CREATE TABLE IF NOT EXISTS `hrm_attendance_clock` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `employee_id` BIGINT NULL,
  `clock_time` DATETIME(3) NULL,
  `type` INT NULL,
  `attendance_time` DATETIME(3) NULL,
  `source_type` INT NULL,
  `status` INT NULL,
  `stage` INT NULL,
  `address` LONGTEXT NULL,
  `longitude` DECIMAL(24,6) NULL,
  `latitude` DECIMAL(24,6) NULL,
  `ssid` LONGTEXT NULL,
  `mac` LONGTEXT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_employee_id (tenant_id,`employee_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-hrm/src/main/java/cn/iocoder/yudao/module/hrm/dal/dataobject/attendance/record/HrmAttendanceLeaveDO.java
CREATE TABLE IF NOT EXISTS `hrm_attendance_leave` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `employee_id` BIGINT NULL,
  `type` VARCHAR(255) NULL,
  `start_time` DATETIME(3) NULL,
  `end_time` DATETIME(3) NULL,
  `day` DECIMAL(24,6) NULL,
  `reason` LONGTEXT NULL,
  `remark` LONGTEXT NULL,
  `approval_status` INT NULL,
  `process_instance_id` LONGTEXT NULL,
  `approval_time` DATETIME(3) NULL,
  `approval_reason` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_employee_id (tenant_id,`employee_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-hrm/src/main/java/cn/iocoder/yudao/module/hrm/dal/dataobject/config/HrmConfigDO.java
CREATE TABLE IF NOT EXISTS `hrm_config` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `type` INT NULL,
  `value` LONGTEXT NULL,
  `sort` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-hrm/src/main/java/cn/iocoder/yudao/module/hrm/dal/dataobject/employee/employment/HrmEmployeeChangeRecordDO.java
CREATE TABLE IF NOT EXISTS `hrm_employee_change_record` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `employee_id` BIGINT NULL,
  `type` INT NULL,
  `reason` INT NULL,
  `old_dept_id` BIGINT NULL,
  `new_dept_id` BIGINT NULL,
  `old_post_name` VARCHAR(255) NULL,
  `new_post_name` VARCHAR(255) NULL,
  `old_post_level` LONGTEXT NULL,
  `new_post_level` LONGTEXT NULL,
  `old_work_address` LONGTEXT NULL,
  `new_work_address` LONGTEXT NULL,
  `old_leader_employee_id` BIGINT NULL,
  `new_leader_employee_id` BIGINT NULL,
  `probation` INT NULL,
  `effect_time` DATETIME(3) NULL,
  `applied_time` DATETIME(3) NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_employee_id (tenant_id,`employee_id`,deleted),
  KEY idx_new_dept_id (tenant_id,`new_dept_id`,deleted),
  KEY idx_new_leader_employee_id (tenant_id,`new_leader_employee_id`,deleted),
  KEY idx_old_dept_id (tenant_id,`old_dept_id`,deleted),
  KEY idx_old_leader_employee_id (tenant_id,`old_leader_employee_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-hrm/src/main/java/cn/iocoder/yudao/module/hrm/dal/dataobject/employee/employment/HrmEmployeeContractDO.java
CREATE TABLE IF NOT EXISTS `hrm_employee_contract` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `employee_id` BIGINT NULL,
  `no` VARCHAR(255) NULL,
  `type` INT NULL,
  `start_time` DATETIME(3) NULL,
  `end_time` DATETIME(3) NULL,
  `term` INT NULL,
  `status` INT NULL,
  `sign_company` LONGTEXT NULL,
  `sign_time` DATETIME(3) NULL,
  `remark` LONGTEXT NULL,
  `expire_remind` BIT(1) NOT NULL DEFAULT b'0',
  `sort` INT NULL,
  `file_urls` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_employee_id (tenant_id,`employee_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-hrm/src/main/java/cn/iocoder/yudao/module/hrm/dal/dataobject/employee/employment/HrmEmployeeQuitInfoDO.java
CREATE TABLE IF NOT EXISTS `hrm_employee_quit_info` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `employee_id` BIGINT NULL,
  `plan_quit_time` DATETIME(3) NULL,
  `apply_quit_time` DATETIME(3) NULL,
  `salary_settlement_time` DATETIME(3) NULL,
  `type` INT NULL,
  `reason` INT NULL,
  `remark` LONGTEXT NULL,
  `old_employee_status` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_employee_id (tenant_id,`employee_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-hrm/src/main/java/cn/iocoder/yudao/module/hrm/dal/dataobject/employee/employment/HrmEmployeeSalaryCardDO.java
CREATE TABLE IF NOT EXISTS `hrm_employee_salary_card` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `employee_id` BIGINT NULL,
  `bank_card_number` LONGTEXT NULL,
  `bank_area_id` INT NULL,
  `bank_name` VARCHAR(255) NULL,
  `bank_branch_name` VARCHAR(255) NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_bank_area_id (tenant_id,`bank_area_id`,deleted),
  KEY idx_employee_id (tenant_id,`employee_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-hrm/src/main/java/cn/iocoder/yudao/module/hrm/dal/dataobject/employee/experience/HrmEmployeeCertificateDO.java
CREATE TABLE IF NOT EXISTS `hrm_employee_certificate` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `employee_id` BIGINT NULL,
  `name` VARCHAR(255) NULL,
  `level` LONGTEXT NULL,
  `no` VARCHAR(255) NULL,
  `start_time` DATETIME(3) NULL,
  `end_time` DATETIME(3) NULL,
  `issuing_authority` LONGTEXT NULL,
  `issuing_time` DATETIME(3) NULL,
  `remark` LONGTEXT NULL,
  `sort` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_employee_id (tenant_id,`employee_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-hrm/src/main/java/cn/iocoder/yudao/module/hrm/dal/dataobject/employee/experience/HrmEmployeeEducationExperienceDO.java
CREATE TABLE IF NOT EXISTS `hrm_employee_education_experience` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `employee_id` BIGINT NULL,
  `education` INT NULL,
  `graduate_school` LONGTEXT NULL,
  `major` LONGTEXT NULL,
  `admission_time` DATETIME(3) NULL,
  `graduation_time` DATETIME(3) NULL,
  `teaching_methods` INT NULL,
  `first_degree` BIT(1) NOT NULL DEFAULT b'0',
  `sort` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_employee_id (tenant_id,`employee_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-hrm/src/main/java/cn/iocoder/yudao/module/hrm/dal/dataobject/employee/experience/HrmEmployeeTrainingExperienceDO.java
CREATE TABLE IF NOT EXISTS `hrm_employee_training_experience` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `employee_id` BIGINT NULL,
  `course` LONGTEXT NULL,
  `organization_name` VARCHAR(255) NULL,
  `start_time` DATETIME(3) NULL,
  `end_time` DATETIME(3) NULL,
  `duration` LONGTEXT NULL,
  `result` LONGTEXT NULL,
  `certificate_name` VARCHAR(255) NULL,
  `remark` LONGTEXT NULL,
  `sort` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_employee_id (tenant_id,`employee_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-hrm/src/main/java/cn/iocoder/yudao/module/hrm/dal/dataobject/employee/experience/HrmEmployeeWorkExperienceDO.java
CREATE TABLE IF NOT EXISTS `hrm_employee_work_experience` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `employee_id` BIGINT NULL,
  `work_unit` LONGTEXT NULL,
  `post_name` VARCHAR(255) NULL,
  `start_time` DATETIME(3) NULL,
  `end_time` DATETIME(3) NULL,
  `reason` LONGTEXT NULL,
  `witness_name` VARCHAR(255) NULL,
  `witness_phone` LONGTEXT NULL,
  `remark` LONGTEXT NULL,
  `sort` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_employee_id (tenant_id,`employee_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-hrm/src/main/java/cn/iocoder/yudao/module/hrm/dal/dataobject/employee/info/HrmEmployeeContactDO.java
CREATE TABLE IF NOT EXISTS `hrm_employee_contact` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `employee_id` BIGINT NULL,
  `name` VARCHAR(255) NULL,
  `relation` LONGTEXT NULL,
  `phone` LONGTEXT NULL,
  `work_unit` LONGTEXT NULL,
  `post_name` VARCHAR(255) NULL,
  `address` LONGTEXT NULL,
  `sort` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_employee_id (tenant_id,`employee_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-hrm/src/main/java/cn/iocoder/yudao/module/hrm/dal/dataobject/employee/info/HrmEmployeeDO.java
CREATE TABLE IF NOT EXISTS `hrm_employee` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(255) NULL,
  `job_number` LONGTEXT NULL,
  `user_id` BIGINT NULL,
  `mobile` VARCHAR(255) NULL,
  `country` LONGTEXT NULL,
  `nation` LONGTEXT NULL,
  `id_type` INT NULL,
  `id_number` LONGTEXT NULL,
  `sex` INT NULL,
  `email` VARCHAR(255) NULL,
  `native_place` LONGTEXT NULL,
  `birthday` DATETIME(3) NULL,
  `age` INT NULL,
  `address` LONGTEXT NULL,
  `highest_education` INT NULL,
  `dept_id` BIGINT NULL,
  `leader_employee_id` BIGINT NULL,
  `entry_status` INT NULL,
  `status` INT NULL,
  `type` INT NULL,
  `entry_time` DATETIME(3) NULL,
  `probation` INT NULL,
  `regular_time` DATETIME(3) NULL,
  `leave_time` DATETIME(3) NULL,
  `post_name` VARCHAR(255) NULL,
  `post_level` LONGTEXT NULL,
  `work_city` LONGTEXT NULL,
  `work_address` LONGTEXT NULL,
  `work_detail_address` LONGTEXT NULL,
  `channel_id` BIGINT NULL,
  `company_age_start_time` DATETIME(3) NULL,
  `company_age` INT NULL,
  `candidate_id` BIGINT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_candidate_id (tenant_id,`candidate_id`,deleted),
  KEY idx_channel_id (tenant_id,`channel_id`,deleted),
  KEY idx_dept_id (tenant_id,`dept_id`,deleted),
  KEY idx_leader_employee_id (tenant_id,`leader_employee_id`,deleted),
  KEY idx_user_id (tenant_id,`user_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-hrm/src/main/java/cn/iocoder/yudao/module/hrm/dal/dataobject/employee/info/HrmEmployeeFileDO.java
CREATE TABLE IF NOT EXISTS `hrm_employee_file` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `employee_id` BIGINT NULL,
  `type` INT NULL,
  `url` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_employee_id (tenant_id,`employee_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-hrm/src/main/java/cn/iocoder/yudao/module/hrm/dal/dataobject/employee/info/HrmEmployeePersonalNoteDO.java
CREATE TABLE IF NOT EXISTS `hrm_employee_personal_note` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `employee_id` BIGINT NULL,
  `content` LONGTEXT NULL,
  `reminder_time` DATETIME(3) NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_employee_id (tenant_id,`employee_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-hrm/src/main/java/cn/iocoder/yudao/module/hrm/dal/dataobject/insurance/config/HrmInsuranceSchemeDO.java
CREATE TABLE IF NOT EXISTS `hrm_insurance_scheme` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(255) NULL,
  `area_id` INT NULL,
  `household_type` LONGTEXT NULL,
  `type` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_area_id (tenant_id,`area_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-hrm/src/main/java/cn/iocoder/yudao/module/hrm/dal/dataobject/insurance/config/HrmInsuranceSchemeProjectDO.java
CREATE TABLE IF NOT EXISTS `hrm_insurance_scheme_project` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `scheme_id` BIGINT NULL,
  `type` INT NULL,
  `name` VARCHAR(255) NULL,
  `base_amount` DECIMAL(24,6) NULL,
  `corporate_rate` DECIMAL(24,6) NULL,
  `personal_rate` DECIMAL(24,6) NULL,
  `corporate_amount` DECIMAL(24,6) NULL,
  `personal_amount` DECIMAL(24,6) NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_scheme_id (tenant_id,`scheme_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-hrm/src/main/java/cn/iocoder/yudao/module/hrm/dal/dataobject/insurance/employee/HrmInsuranceEmployeeInfoDO.java
CREATE TABLE IF NOT EXISTS `hrm_insurance_employee_info` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `employee_id` BIGINT NULL,
  `first_social_security` BIT(1) NOT NULL DEFAULT b'0',
  `first_accumulation_fund` BIT(1) NOT NULL DEFAULT b'0',
  `social_security_number` LONGTEXT NULL,
  `accumulation_fund_number` LONGTEXT NULL,
  `social_security_start_month` DATETIME(3) NULL,
  `scheme_id` BIGINT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_employee_id (tenant_id,`employee_id`,deleted),
  KEY idx_scheme_id (tenant_id,`scheme_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-hrm/src/main/java/cn/iocoder/yudao/module/hrm/dal/dataobject/insurance/monthrecord/HrmInsuranceMonthEmployeeRecordDO.java
CREATE TABLE IF NOT EXISTS `hrm_insurance_month_employee_record` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `month_record_id` BIGINT NULL,
  `employee_id` BIGINT NULL,
  `scheme_id` BIGINT NULL,
  `year` INT NULL,
  `month` INT NULL,
  `personal_insurance_amount` DECIMAL(24,6) NULL,
  `personal_provident_fund_amount` DECIMAL(24,6) NULL,
  `corporate_insurance_amount` DECIMAL(24,6) NULL,
  `corporate_provident_fund_amount` DECIMAL(24,6) NULL,
  `status` INT NULL,
  `projects` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_employee_id (tenant_id,`employee_id`,deleted),
  KEY idx_month_record_id (tenant_id,`month_record_id`,deleted),
  KEY idx_scheme_id (tenant_id,`scheme_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-hrm/src/main/java/cn/iocoder/yudao/module/hrm/dal/dataobject/insurance/monthrecord/HrmInsuranceMonthRecordDO.java
CREATE TABLE IF NOT EXISTS `hrm_insurance_month_record` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `title` VARCHAR(255) NULL,
  `year` INT NULL,
  `month` INT NULL,
  `insured_employee_count` INT NULL,
  `stopped_employee_count` INT NULL,
  `status` INT NULL,
  `personal_insurance_amount` DECIMAL(24,6) NULL,
  `personal_provident_fund_amount` DECIMAL(24,6) NULL,
  `corporate_insurance_amount` DECIMAL(24,6) NULL,
  `corporate_provident_fund_amount` DECIMAL(24,6) NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-hrm/src/main/java/cn/iocoder/yudao/module/hrm/dal/dataobject/performance/assessment/HrmPerformanceAssessmentActionRecordDO.java
CREATE TABLE IF NOT EXISTS `hrm_performance_assessment_action_record` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `assessment_id` BIGINT NULL,
  `stage_id` BIGINT NULL,
  `employee_id` BIGINT NULL,
  `type` INT NULL,
  `title` VARCHAR(255) NULL,
  `content` LONGTEXT NULL,
  `file_urls` LONGTEXT NULL,
  `status` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_assessment_id (tenant_id,`assessment_id`,deleted),
  KEY idx_employee_id (tenant_id,`employee_id`,deleted),
  KEY idx_stage_id (tenant_id,`stage_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-hrm/src/main/java/cn/iocoder/yudao/module/hrm/dal/dataobject/performance/assessment/HrmPerformanceAssessmentAppealRecordDO.java
CREATE TABLE IF NOT EXISTS `hrm_performance_assessment_appeal_record` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `assessment_id` BIGINT NULL,
  `stage_id` BIGINT NULL,
  `status` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_assessment_id (tenant_id,`assessment_id`,deleted),
  KEY idx_stage_id (tenant_id,`stage_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-hrm/src/main/java/cn/iocoder/yudao/module/hrm/dal/dataobject/performance/assessment/HrmPerformanceAssessmentDimensionDO.java
CREATE TABLE IF NOT EXISTS `hrm_performance_assessment_dimension` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `assessment_id` BIGINT NULL,
  `name` VARCHAR(255) NULL,
  `quota_type` INT NULL,
  `weight` DECIMAL(24,6) NULL,
  `remark` LONGTEXT NULL,
  `allow_edit` BIT(1) NOT NULL DEFAULT b'0',
  `sort` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_assessment_id (tenant_id,`assessment_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-hrm/src/main/java/cn/iocoder/yudao/module/hrm/dal/dataobject/performance/assessment/HrmPerformanceAssessmentDO.java
CREATE TABLE IF NOT EXISTS `hrm_performance_assessment` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `plan_id` BIGINT NULL,
  `employee_id` BIGINT NULL,
  `status` INT NULL,
  `process_status` INT NULL,
  `stage_type` INT NULL,
  `stage_sort` INT NULL,
  `score` DECIMAL(24,6) NULL,
  `result_level` LONGTEXT NULL,
  `coefficient` DECIMAL(24,6) NULL,
  `target_confirmation_result` INT NULL,
  `target_confirmation_comment` LONGTEXT NULL,
  `target_confirmation_time` DATETIME(3) NULL,
  `self_comment` LONGTEXT NULL,
  `reviewer_comment` LONGTEXT NULL,
  `result_comment` LONGTEXT NULL,
  `result_confirmation_time` DATETIME(3) NULL,
  `result_audit_status` INT NULL,
  `result_audit_time` DATETIME(3) NULL,
  `result_audit_reason` LONGTEXT NULL,
  `appeal_reason` LONGTEXT NULL,
  `appeal_file_urls` LONGTEXT NULL,
  `appeal_submit_time` DATETIME(3) NULL,
  `appeal_status` INT NULL,
  `appeal_time` DATETIME(3) NULL,
  `appeal_comment` LONGTEXT NULL,
  `archive_time` DATETIME(3) NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_employee_id (tenant_id,`employee_id`,deleted),
  KEY idx_plan_id (tenant_id,`plan_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-hrm/src/main/java/cn/iocoder/yudao/module/hrm/dal/dataobject/performance/assessment/HrmPerformanceAssessmentQuotaDO.java
CREATE TABLE IF NOT EXISTS `hrm_performance_assessment_quota` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `assessment_id` BIGINT NULL,
  `dimension_id` BIGINT NULL,
  `preset` BIT(1) NOT NULL DEFAULT b'0',
  `name` VARCHAR(255) NULL,
  `description` LONGTEXT NULL,
  `standard` LONGTEXT NULL,
  `weight` DECIMAL(24,6) NULL,
  `score_type` INT NULL,
  `target_value` LONGTEXT NULL,
  `actual_value` LONGTEXT NULL,
  `self_score` DECIMAL(24,6) NULL,
  `reviewer_score` DECIMAL(24,6) NULL,
  `final_score` DECIMAL(24,6) NULL,
  `sort` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_assessment_id (tenant_id,`assessment_id`,deleted),
  KEY idx_dimension_id (tenant_id,`dimension_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-hrm/src/main/java/cn/iocoder/yudao/module/hrm/dal/dataobject/performance/assessment/HrmPerformanceAssessmentQuotaScoreDO.java
CREATE TABLE IF NOT EXISTS `hrm_performance_assessment_quota_score` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `assessment_stage_id` BIGINT NULL,
  `assessment_quota_id` BIGINT NULL,
  `score` DECIMAL(24,6) NULL,
  `comment` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_assessment_quota_id (tenant_id,`assessment_quota_id`,deleted),
  KEY idx_assessment_stage_id (tenant_id,`assessment_stage_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-hrm/src/main/java/cn/iocoder/yudao/module/hrm/dal/dataobject/performance/assessment/HrmPerformanceAssessmentStageDO.java
CREATE TABLE IF NOT EXISTS `hrm_performance_assessment_stage` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `assessment_id` BIGINT NULL,
  `type` INT NULL,
  `name` VARCHAR(255) NULL,
  `handler_employee_id` BIGINT NULL,
  `rater_type` INT NULL,
  `weight` DECIMAL(24,6) NULL,
  `scoring_type` INT NULL,
  `visible_content` INT NULL,
  `required_setting` BIT(1) NOT NULL DEFAULT b'0',
  `reject_authority` BIT(1) NOT NULL DEFAULT b'0',
  `sort` INT NULL,
  `status` INT NULL,
  `score` DECIMAL(24,6) NULL,
  `result_level` LONGTEXT NULL,
  `comment` LONGTEXT NULL,
  `reject_reason` LONGTEXT NULL,
  `submit_time` DATETIME(3) NULL,
  `deadline_time` DATETIME(3) NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_assessment_id (tenant_id,`assessment_id`,deleted),
  KEY idx_handler_employee_id (tenant_id,`handler_employee_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-hrm/src/main/java/cn/iocoder/yudao/module/hrm/dal/dataobject/performance/config/HrmPerformanceAssessmentTemplateDO.java
CREATE TABLE IF NOT EXISTS `hrm_performance_assessment_template` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(255) NULL,
  `illustrate` LONGTEXT NULL,
  `score_calculation` INT NULL,
  `upper_limit_type` INT NULL,
  `upper_limit_score` DECIMAL(24,6) NULL,
  `dimension_count` INT NULL,
  `quota_count` INT NULL,
  `dimensions` LONGTEXT NULL,
  `status` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-hrm/src/main/java/cn/iocoder/yudao/module/hrm/dal/dataobject/performance/config/HrmPerformanceResultTemplateDO.java
CREATE TABLE IF NOT EXISTS `hrm_performance_result_template` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(255) NULL,
  `status` INT NULL,
  `levels` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-hrm/src/main/java/cn/iocoder/yudao/module/hrm/dal/dataobject/performance/plan/HrmPerformancePlanDO.java
CREATE TABLE IF NOT EXISTS `hrm_performance_plan` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `status` INT NULL,
  `stage_type` INT NULL,
  `operation_type` INT NULL,
  `terminate_time` DATETIME(3) NULL,
  `name` VARCHAR(255) NULL,
  `cycle_type` INT NULL,
  `cycle` LONGTEXT NULL,
  `quarter` INT NULL,
  `start_time` DATETIME(3) NULL,
  `end_time` DATETIME(3) NULL,
  `description` LONGTEXT NULL,
  `scopes` LONGTEXT NULL,
  `assessment_template_id` BIGINT NULL,
  `assessment_config` LONGTEXT NULL,
  `quota_setting_type` INT NULL,
  `target_confirmation` BIT(1) NOT NULL DEFAULT b'0',
  `target_confirmation_stage` LONGTEXT NULL,
  `review_stages` LONGTEXT NULL,
  `result_audit` BIT(1) NOT NULL DEFAULT b'0',
  `result_audit_stages` LONGTEXT NULL,
  `result_confirmation` BIT(1) NOT NULL DEFAULT b'0',
  `appeal_stages` LONGTEXT NULL,
  `appeal_timeout_days` INT NULL,
  `appeal_timeout_action` INT NULL,
  `result_template_id` BIGINT NULL,
  `result_config` LONGTEXT NULL,
  `sync_to_salary` BIT(1) NOT NULL DEFAULT b'0',
  `paid_for_month` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_assessment_template_id (tenant_id,`assessment_template_id`,deleted),
  KEY idx_result_template_id (tenant_id,`result_template_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-hrm/src/main/java/cn/iocoder/yudao/module/hrm/dal/dataobject/recruit/candidate/HrmRecruitCandidateDO.java
CREATE TABLE IF NOT EXISTS `hrm_recruit_candidate` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(255) NULL,
  `mobile` VARCHAR(255) NULL,
  `sex` INT NULL,
  `age` INT NULL,
  `email` VARCHAR(255) NULL,
  `post_id` BIGINT NULL,
  `stage_number` INT NULL,
  `work_time` INT NULL,
  `education` INT NULL,
  `graduate_school` LONGTEXT NULL,
  `latest_work_place` LONGTEXT NULL,
  `channel_id` BIGINT NULL,
  `remark` LONGTEXT NULL,
  `status` INT NULL,
  `eliminate` LONGTEXT NULL,
  `status_update_time` DATETIME(3) NULL,
  `entry_time` DATETIME(3) NULL,
  `resume_urls` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_channel_id (tenant_id,`channel_id`,deleted),
  KEY idx_post_id (tenant_id,`post_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-hrm/src/main/java/cn/iocoder/yudao/module/hrm/dal/dataobject/recruit/candidate/HrmRecruitInterviewDO.java
CREATE TABLE IF NOT EXISTS `hrm_recruit_interview` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `candidate_id` BIGINT NULL,
  `type` INT NULL,
  `stage_number` INT NULL,
  `interview_employee_id` BIGINT NULL,
  `other_interview_employee_ids` LONGTEXT NULL,
  `interview_time` DATETIME(3) NULL,
  `address` LONGTEXT NULL,
  `remark` LONGTEXT NULL,
  `result` INT NULL,
  `evaluate` LONGTEXT NULL,
  `cancel_reason` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_candidate_id (tenant_id,`candidate_id`,deleted),
  KEY idx_interview_employee_id (tenant_id,`interview_employee_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-hrm/src/main/java/cn/iocoder/yudao/module/hrm/dal/dataobject/recruit/config/HrmRecruitChannelDO.java
CREATE TABLE IF NOT EXISTS `hrm_recruit_channel` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `system_flag` BIT(1) NOT NULL DEFAULT b'0',
  `status` INT NULL,
  `name` VARCHAR(255) NULL,
  `sort` INT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-hrm/src/main/java/cn/iocoder/yudao/module/hrm/dal/dataobject/recruit/post/HrmRecruitPostDO.java
CREATE TABLE IF NOT EXISTS `hrm_recruit_post` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `post_name` VARCHAR(255) NULL,
  `dept_id` BIGINT NULL,
  `job_nature` INT NULL,
  `area_id` INT NULL,
  `recruit_num` INT NULL,
  `reason` LONGTEXT NULL,
  `work_time` INT NULL,
  `education_require` INT NULL,
  `min_salary` DECIMAL(24,6) NULL,
  `max_salary` DECIMAL(24,6) NULL,
  `salary_unit` INT NULL,
  `min_age` INT NULL,
  `max_age` INT NULL,
  `latest_entry_time` DATETIME(3) NULL,
  `owner_employee_id` BIGINT NULL,
  `interview_employee_ids` LONGTEXT NULL,
  `description` LONGTEXT NULL,
  `emergency_level` INT NULL,
  `post_type_id` BIGINT NULL,
  `status` INT NULL,
  `stop_reason` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_area_id (tenant_id,`area_id`,deleted),
  KEY idx_dept_id (tenant_id,`dept_id`,deleted),
  KEY idx_owner_employee_id (tenant_id,`owner_employee_id`,deleted),
  KEY idx_post_type_id (tenant_id,`post_type_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-hrm/src/main/java/cn/iocoder/yudao/module/hrm/dal/dataobject/recruit/post/HrmRecruitPostTypeDO.java
CREATE TABLE IF NOT EXISTS `hrm_recruit_post_type` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(255) NULL,
  `parent_id` BIGINT NULL,
  `sort` INT NULL,
  `status` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_parent_id (tenant_id,`parent_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-hrm/src/main/java/cn/iocoder/yudao/module/hrm/dal/dataobject/salary/config/HrmSalaryChangeTemplateDO.java
CREATE TABLE IF NOT EXISTS `hrm_salary_change_template` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(255) NULL,
  `default_status` BIT(1) NOT NULL DEFAULT b'0',
  `options` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-hrm/src/main/java/cn/iocoder/yudao/module/hrm/dal/dataobject/salary/config/HrmSalaryConfigDO.java
CREATE TABLE IF NOT EXISTS `hrm_salary_config` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `cycle_start_day` INT NULL,
  `cycle_end_day` INT NULL,
  `social_security_month_type` INT NULL,
  `start_year` INT NULL,
  `start_month` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-hrm/src/main/java/cn/iocoder/yudao/module/hrm/dal/dataobject/salary/config/HrmSalaryGroupDO.java
CREATE TABLE IF NOT EXISTS `hrm_salary_group` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(255) NULL,
  `salary_standard` DECIMAL(24,6) NULL,
  `change_rule` LONGTEXT NULL,
  `dept_ids` LONGTEXT NULL,
  `employee_ids` LONGTEXT NULL,
  `tax_rule_id` BIGINT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_tax_rule_id (tenant_id,`tax_rule_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-hrm/src/main/java/cn/iocoder/yudao/module/hrm/dal/dataobject/salary/config/HrmSalaryOptionDO.java
CREATE TABLE IF NOT EXISTS `hrm_salary_option` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `template_id` BIGINT NULL,
  `code` INT NULL,
  `parent_code` INT NULL,
  `name` VARCHAR(255) NULL,
  `remark` LONGTEXT NULL,
  `system_flag` BIT(1) NOT NULL DEFAULT b'0',
  `type` INT NULL,
  `visible` BIT(1) NOT NULL DEFAULT b'0',
  `enabled` BIT(1) NOT NULL DEFAULT b'0',
  `tax_enabled` BIT(1) NOT NULL DEFAULT b'0',
  `calculate_enabled` BIT(1) NOT NULL DEFAULT b'0',
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_template_id (tenant_id,`template_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-hrm/src/main/java/cn/iocoder/yudao/module/hrm/dal/dataobject/salary/config/HrmSalaryOptionTemplateDO.java
CREATE TABLE IF NOT EXISTS `hrm_salary_option_template` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `code` INT NULL,
  `parent_code` INT NULL,
  `name` VARCHAR(255) NULL,
  `remark` LONGTEXT NULL,
  `system_flag` BIT(1) NOT NULL DEFAULT b'0',
  `type` INT NULL,
  `visible` BIT(1) NOT NULL DEFAULT b'0',
  `tax_enabled` BIT(1) NOT NULL DEFAULT b'0',
  `calculate_enabled` BIT(1) NOT NULL DEFAULT b'0',
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-hrm/src/main/java/cn/iocoder/yudao/module/hrm/dal/dataobject/salary/config/HrmSalaryTaxRuleDO.java
CREATE TABLE IF NOT EXISTS `hrm_salary_tax_rule` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(255) NULL,
  `type` INT NULL,
  `tax_enabled` BIT(1) NOT NULL DEFAULT b'0',
  `threshold` DECIMAL(24,6) NULL,
  `decimal_scale` INT NULL,
  `cycle_type` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-hrm/src/main/java/cn/iocoder/yudao/module/hrm/dal/dataobject/salary/employee/HrmSalaryChangeRecordDO.java
CREATE TABLE IF NOT EXISTS `hrm_salary_change_record` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `employee_id` BIGINT NULL,
  `type` INT NULL,
  `reason` INT NULL,
  `effect_time` DATETIME(3) NULL,
  `before_total` DECIMAL(24,6) NULL,
  `after_total` DECIMAL(24,6) NULL,
  `probation_before_total` DECIMAL(24,6) NULL,
  `probation_after_total` DECIMAL(24,6) NULL,
  `salary_options` LONGTEXT NULL,
  `probation_salary_options` LONGTEXT NULL,
  `status` INT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_employee_id (tenant_id,`employee_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-hrm/src/main/java/cn/iocoder/yudao/module/hrm/dal/dataobject/salary/employee/HrmSalaryEmployeeInfoDO.java
CREATE TABLE IF NOT EXISTS `hrm_salary_employee_info` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `employee_id` BIGINT NULL,
  `change_reason` INT NULL,
  `effect_time` DATETIME(3) NULL,
  `change_type` INT NULL,
  `probation_salary` DECIMAL(24,6) NULL,
  `regular_salary` DECIMAL(24,6) NULL,
  `remark` LONGTEXT NULL,
  `salary_options` LONGTEXT NULL,
  `probation_salary_options` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_employee_id (tenant_id,`employee_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-hrm/src/main/java/cn/iocoder/yudao/module/hrm/dal/dataobject/salary/monthrecord/HrmSalaryMonthEmployeeRecordDO.java
CREATE TABLE IF NOT EXISTS `hrm_salary_month_employee_record` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `month_record_id` BIGINT NULL,
  `employee_id` BIGINT NULL,
  `actual_work_day` DECIMAL(24,6) NULL,
  `need_work_day` DECIMAL(24,6) NULL,
  `year` INT NULL,
  `month` INT NULL,
  `expected_pay_salary` DECIMAL(24,6) NULL,
  `taxable_salary` DECIMAL(24,6) NULL,
  `personal_tax` DECIMAL(24,6) NULL,
  `real_pay_salary` DECIMAL(24,6) NULL,
  `option_values` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_employee_id (tenant_id,`employee_id`,deleted),
  KEY idx_month_record_id (tenant_id,`month_record_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-hrm/src/main/java/cn/iocoder/yudao/module/hrm/dal/dataobject/salary/monthrecord/HrmSalaryMonthRecordDO.java
CREATE TABLE IF NOT EXISTS `hrm_salary_month_record` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `title` VARCHAR(255) NULL,
  `year` INT NULL,
  `month` INT NULL,
  `employee_count` INT NULL,
  `start_time` DATETIME(3) NULL,
  `end_time` DATETIME(3) NULL,
  `expected_pay_salary` DECIMAL(24,6) NULL,
  `personal_tax` DECIMAL(24,6) NULL,
  `real_pay_salary` DECIMAL(24,6) NULL,
  `personal_insurance_amount` DECIMAL(24,6) NULL,
  `personal_provident_fund_amount` DECIMAL(24,6) NULL,
  `corporate_insurance_amount` DECIMAL(24,6) NULL,
  `corporate_provident_fund_amount` DECIMAL(24,6) NULL,
  `option_headers` LONGTEXT NULL,
  `status` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-hrm/src/main/java/cn/iocoder/yudao/module/hrm/dal/dataobject/salary/slip/HrmSalarySlipDO.java
CREATE TABLE IF NOT EXISTS `hrm_salary_slip` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `send_record_id` BIGINT NULL,
  `month_employee_record_id` BIGINT NULL,
  `employee_id` BIGINT NULL,
  `year` INT NULL,
  `month` INT NULL,
  `read_status` INT NULL,
  `real_pay_salary` DECIMAL(24,6) NULL,
  `remark` LONGTEXT NULL,
  `options` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_employee_id (tenant_id,`employee_id`,deleted),
  KEY idx_month_employee_record_id (tenant_id,`month_employee_record_id`,deleted),
  KEY idx_send_record_id (tenant_id,`send_record_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-hrm/src/main/java/cn/iocoder/yudao/module/hrm/dal/dataobject/salary/slip/HrmSalarySlipSendRecordDO.java
CREATE TABLE IF NOT EXISTS `hrm_salary_slip_send_record` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `month_record_id` BIGINT NULL,
  `employee_count` INT NULL,
  `send_employee_count` INT NULL,
  `year` INT NULL,
  `month` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_month_record_id (tenant_id,`month_record_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-hrm/src/main/java/cn/iocoder/yudao/module/hrm/dal/dataobject/salary/slip/HrmSalarySlipTemplateDO.java
CREATE TABLE IF NOT EXISTS `hrm_salary_slip_template` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(255) NULL,
  `hide_empty` BIT(1) NOT NULL DEFAULT b'0',
  `default_status` BIT(1) NOT NULL DEFAULT b'0',
  `options` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-fms/src/main/java/cn/iocoder/yudao/module/fms/dal/dataobject/closing/FmsClosingPeriodDO.java
CREATE TABLE IF NOT EXISTS `fms_closing_period` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `closing_time` DATETIME(3) NULL,
  `account_set_id` BIGINT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_account_set_id (tenant_id,`account_set_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-fms/src/main/java/cn/iocoder/yudao/module/fms/dal/dataobject/closing/FmsClosingSchemeDO.java
CREATE TABLE IF NOT EXISTS `fms_closing` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(255) NULL,
  `period_end` BIT(1) NOT NULL DEFAULT b'0',
  `subject_id` BIGINT NULL,
  `formula_rule` INT NULL,
  `time_type` INT NULL,
  `voucher_word_id` BIGINT NULL,
  `digest` LONGTEXT NULL,
  `voucher_type` INT NULL,
  `prior_year_adjustment_subject_id` BIGINT NULL,
  `adjustment_closing_subject_id` BIGINT NULL,
  `other_closing_subject_id` BIGINT NULL,
  `reverse_balance` BIT(1) NOT NULL DEFAULT b'0',
  `type` INT NULL,
  `account_set_id` BIGINT NULL,
  `closing_day` INT NULL,
  `subject_rules` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_account_set_id (tenant_id,`account_set_id`,deleted),
  KEY idx_adjustment_closing_subject_id (tenant_id,`adjustment_closing_subject_id`,deleted),
  KEY idx_other_closing_subject_id (tenant_id,`other_closing_subject_id`,deleted),
  KEY idx_prior_year_adjustment_subject_id (tenant_id,`prior_year_adjustment_subject_id`,deleted),
  KEY idx_subject_id (tenant_id,`subject_id`,deleted),
  KEY idx_voucher_word_id (tenant_id,`voucher_word_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-fms/src/main/java/cn/iocoder/yudao/module/fms/dal/dataobject/closing/FmsClosingTemplateDO.java
CREATE TABLE IF NOT EXISTS `fms_closing_template` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `account_set_id` BIGINT NULL,
  `preset_code` VARCHAR(255) NULL,
  `name` VARCHAR(255) NULL,
  `category` INT NULL,
  `period_end` BIT(1) NOT NULL DEFAULT b'0',
  `subject_id` BIGINT NULL,
  `formula_rule` INT NULL,
  `time_type` INT NULL,
  `subject_rules` LONGTEXT NULL,
  `sort` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_account_set_id (tenant_id,`account_set_id`,deleted),
  KEY idx_subject_id (tenant_id,`subject_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-fms/src/main/java/cn/iocoder/yudao/module/fms/dal/dataobject/closing/FmsClosingVoucherDO.java
CREATE TABLE IF NOT EXISTS `fms_closing_voucher` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `closing_id` BIGINT NULL,
  `voucher_id` BIGINT NULL,
  `voucher_time` DATETIME(3) NULL,
  `amount` DECIMAL(24,6) NULL,
  `closed` BIT(1) NOT NULL DEFAULT b'0',
  `account_set_id` BIGINT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_account_set_id (tenant_id,`account_set_id`,deleted),
  KEY idx_closing_id (tenant_id,`closing_id`,deleted),
  KEY idx_voucher_id (tenant_id,`voucher_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-fms/src/main/java/cn/iocoder/yudao/module/fms/dal/dataobject/config/FmsAccountSetDO.java
CREATE TABLE IF NOT EXISTS `fms_account_set` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `company_code` VARCHAR(255) NULL,
  `company_name` VARCHAR(255) NULL,
  `company_profile` LONGTEXT NULL,
  `industry` LONGTEXT NULL,
  `location` LONGTEXT NULL,
  `legal_representative` LONGTEXT NULL,
  `legal_representative_id_number` LONGTEXT NULL,
  `business_license_number` LONGTEXT NULL,
  `organization_code` VARCHAR(255) NULL,
  `remark` LONGTEXT NULL,
  `contact_name` VARCHAR(255) NULL,
  `office_telephone` LONGTEXT NULL,
  `mobile` VARCHAR(255) NULL,
  `fax_number` LONGTEXT NULL,
  `qq_number` LONGTEXT NULL,
  `email` VARCHAR(255) NULL,
  `other_contact` LONGTEXT NULL,
  `address` LONGTEXT NULL,
  `currency_id` BIGINT NULL,
  `start_time` DATETIME(3) NULL,
  `standard` INT NULL,
  `initialized` BIT(1) NOT NULL DEFAULT b'0',
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_currency_id (tenant_id,`currency_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-fms/src/main/java/cn/iocoder/yudao/module/fms/dal/dataobject/config/FmsAccountUserDO.java
CREATE TABLE IF NOT EXISTS `fms_account_user` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `account_set_id` BIGINT NULL,
  `user_id` BIGINT NULL,
  `default_status` BIT(1) NOT NULL DEFAULT b'0',
  `founder` BIT(1) NOT NULL DEFAULT b'0',
  `level` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_account_set_id (tenant_id,`account_set_id`,deleted),
  KEY idx_user_id (tenant_id,`user_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-fms/src/main/java/cn/iocoder/yudao/module/fms/dal/dataobject/config/FmsAuxiliaryCombinationDO.java
CREATE TABLE IF NOT EXISTS `fms_assist_combination` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `subject_id` BIGINT NULL,
  `account_set_id` BIGINT NULL,
  `items` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_account_set_id (tenant_id,`account_set_id`,deleted),
  KEY idx_subject_id (tenant_id,`subject_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-fms/src/main/java/cn/iocoder/yudao/module/fms/dal/dataobject/config/FmsAuxiliaryItemDO.java
CREATE TABLE IF NOT EXISTS `fms_auxiliary_item` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `code` VARCHAR(255) NULL,
  `name` VARCHAR(255) NULL,
  `auxiliary_type_id` BIGINT NULL,
  `status` INT NULL,
  `account_set_id` BIGINT NULL,
  `remark` LONGTEXT NULL,
  `specification` LONGTEXT NULL,
  `unit` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_account_set_id (tenant_id,`account_set_id`,deleted),
  KEY idx_auxiliary_type_id (tenant_id,`auxiliary_type_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-fms/src/main/java/cn/iocoder/yudao/module/fms/dal/dataobject/config/FmsAuxiliaryTypeDO.java
CREATE TABLE IF NOT EXISTS `fms_auxiliary_type` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(255) NULL,
  `system_preset` BIT(1) NOT NULL DEFAULT b'0',
  `account_set_id` BIGINT NULL,
  `type` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_account_set_id (tenant_id,`account_set_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-fms/src/main/java/cn/iocoder/yudao/module/fms/dal/dataobject/config/FmsCurrencyDO.java
CREATE TABLE IF NOT EXISTS `fms_currency` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `code` VARCHAR(255) NULL,
  `name` VARCHAR(255) NULL,
  `exchange_rate` DECIMAL(24,6) NULL,
  `standard` BIT(1) NOT NULL DEFAULT b'0',
  `account_set_id` BIGINT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_account_set_id (tenant_id,`account_set_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-fms/src/main/java/cn/iocoder/yudao/module/fms/dal/dataobject/config/FmsDigestDO.java
CREATE TABLE IF NOT EXISTS `fms_digest` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `content` LONGTEXT NULL,
  `account_set_id` BIGINT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_account_set_id (tenant_id,`account_set_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-fms/src/main/java/cn/iocoder/yudao/module/fms/dal/dataobject/config/FmsFinanceIndicatorDO.java
CREATE TABLE IF NOT EXISTS `fms_finance_indicator` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `account_set_id` BIGINT NULL,
  `name` VARCHAR(255) NULL,
  `code` VARCHAR(255) NULL,
  `type` INT NULL,
  `formula` LONGTEXT NULL,
  `sort` INT NULL,
  `status` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_account_set_id (tenant_id,`account_set_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-fms/src/main/java/cn/iocoder/yudao/module/fms/dal/dataobject/config/FmsFinanceParameterDO.java
CREATE TABLE IF NOT EXISTS `fms_finance_parameter` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `account_set_id` BIGINT NULL,
  `level` INT NULL,
  `subject_code_rule` LONGTEXT NULL,
  `ledger_balance_mode` INT NULL,
  `deficit_check` BIT(1) NOT NULL DEFAULT b'0',
  `voucher_review_required` BIT(1) NOT NULL DEFAULT b'0',
  `asset_period_locked` BIT(1) NOT NULL DEFAULT b'0',
  `taxpayer_name` VARCHAR(255) NULL,
  `taxpayer_number` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_account_set_id (tenant_id,`account_set_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-fms/src/main/java/cn/iocoder/yudao/module/fms/dal/dataobject/config/FmsInitialBalanceDO.java
CREATE TABLE IF NOT EXISTS `fms_initial_balance` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `subject_id` BIGINT NULL,
  `auxiliary_accounting` BIT(1) NOT NULL DEFAULT b'0',
  `opening_amount` DECIMAL(24,6) NULL,
  `opening_quantity` DECIMAL(24,6) NULL,
  `year_debit_amount` DECIMAL(24,6) NULL,
  `year_debit_quantity` DECIMAL(24,6) NULL,
  `year_credit_amount` DECIMAL(24,6) NULL,
  `year_credit_quantity` DECIMAL(24,6) NULL,
  `year_opening_amount` DECIMAL(24,6) NULL,
  `year_opening_quantity` DECIMAL(24,6) NULL,
  `profit_loss_amount` DECIMAL(24,6) NULL,
  `profit_loss_quantity` DECIMAL(24,6) NULL,
  `account_set_id` BIGINT NULL,
  `assist_balances` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_account_set_id (tenant_id,`account_set_id`,deleted),
  KEY idx_subject_id (tenant_id,`subject_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-fms/src/main/java/cn/iocoder/yudao/module/fms/dal/dataobject/config/FmsSubjectDO.java
CREATE TABLE IF NOT EXISTS `fms_subject` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `code` VARCHAR(255) NULL,
  `name` VARCHAR(255) NULL,
  `parent_id` BIGINT NULL,
  `type` INT NULL,
  `category` INT NULL,
  `balance_direction` INT NULL,
  `quantity_unit` LONGTEXT NULL,
  `cash` BIT(1) NOT NULL DEFAULT b'0',
  `status` INT NULL,
  `level` INT NULL,
  `quantity_accounting` BIT(1) NOT NULL DEFAULT b'0',
  `account_set_id` BIGINT NULL,
  `auxiliary_type_ids` LONGTEXT NULL,
  `currency_ids` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_account_set_id (tenant_id,`account_set_id`,deleted),
  KEY idx_parent_id (tenant_id,`parent_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-fms/src/main/java/cn/iocoder/yudao/module/fms/dal/dataobject/config/FmsSubjectTemplateDO.java
CREATE TABLE IF NOT EXISTS `fms_subject_template` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `code` VARCHAR(255) NULL,
  `name` VARCHAR(255) NULL,
  `parent_id` BIGINT NULL,
  `type` INT NULL,
  `category` INT NULL,
  `balance_direction` INT NULL,
  `quantity_unit` LONGTEXT NULL,
  `cash` BIT(1) NOT NULL DEFAULT b'0',
  `status` INT NULL,
  `level` INT NULL,
  `quantity_accounting` BIT(1) NOT NULL DEFAULT b'0',
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_parent_id (tenant_id,`parent_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-fms/src/main/java/cn/iocoder/yudao/module/fms/dal/dataobject/config/FmsVoucherTemplateCategoryDO.java
CREATE TABLE IF NOT EXISTS `fms_voucher_template_category` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(255) NULL,
  `account_set_id` BIGINT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_account_set_id (tenant_id,`account_set_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-fms/src/main/java/cn/iocoder/yudao/module/fms/dal/dataobject/config/FmsVoucherTemplateDO.java
CREATE TABLE IF NOT EXISTS `fms_voucher_template` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(255) NULL,
  `category_id` BIGINT NULL,
  `entries` LONGTEXT NULL,
  `account_set_id` BIGINT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_account_set_id (tenant_id,`account_set_id`,deleted),
  KEY idx_category_id (tenant_id,`category_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-fms/src/main/java/cn/iocoder/yudao/module/fms/dal/dataobject/config/FmsVoucherWordDO.java
CREATE TABLE IF NOT EXISTS `fms_voucher_word` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(255) NULL,
  `print_title` LONGTEXT NULL,
  `default_status` BIT(1) NOT NULL DEFAULT b'0',
  `sort` INT NULL,
  `account_set_id` BIGINT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_account_set_id (tenant_id,`account_set_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-fms/src/main/java/cn/iocoder/yudao/module/fms/dal/dataobject/report/balance/FmsBalanceSheetConfigDO.java
CREATE TABLE IF NOT EXISTS `fms_balance_sheet_config` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(255) NULL,
  `row_no` INT NULL,
  `formula` LONGTEXT NULL,
  `remark` LONGTEXT NULL,
  `editable` BIT(1) NOT NULL DEFAULT b'0',
  `sort` INT NULL,
  `account_set_id` BIGINT NULL,
  `level` INT NULL,
  `row_id` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_account_set_id (tenant_id,`account_set_id`,deleted),
  KEY idx_row_id (tenant_id,`row_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-fms/src/main/java/cn/iocoder/yudao/module/fms/dal/dataobject/report/balance/FmsBalanceSheetReportDO.java
CREATE TABLE IF NOT EXISTS `fms_balance_sheet_report` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `from_period` INT NULL,
  `to_period` INT NULL,
  `type` INT NULL,
  `level` INT NULL,
  `name` VARCHAR(255) NULL,
  `row_no` INT NULL,
  `formula` LONGTEXT NULL,
  `remark` LONGTEXT NULL,
  `editable` BIT(1) NOT NULL DEFAULT b'0',
  `sort` INT NULL,
  `opening_amount` DECIMAL(24,6) NULL,
  `closing_amount` DECIMAL(24,6) NULL,
  `account_set_id` BIGINT NULL,
  `settled` BIT(1) NOT NULL DEFAULT b'0',
  `row_id` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_account_set_id (tenant_id,`account_set_id`,deleted),
  KEY idx_row_id (tenant_id,`row_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-fms/src/main/java/cn/iocoder/yudao/module/fms/dal/dataobject/report/cashflow/FmsCashFlowExtendConfigDO.java
CREATE TABLE IF NOT EXISTS `fms_cash_flow_extend_config` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(255) NULL,
  `row_no` INT NULL,
  `formula` LONGTEXT NULL,
  `remark` LONGTEXT NULL,
  `category` INT NULL,
  `type` INT NULL,
  `current_amount` DECIMAL(24,6) NULL,
  `year_amount` DECIMAL(24,6) NULL,
  `editable` BIT(1) NOT NULL DEFAULT b'0',
  `account_set_id` BIGINT NULL,
  `sort` INT NULL,
  `level` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_account_set_id (tenant_id,`account_set_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-fms/src/main/java/cn/iocoder/yudao/module/fms/dal/dataobject/report/cashflow/FmsCashFlowExtendDataDO.java
CREATE TABLE IF NOT EXISTS `fms_cash_flow_extend_data` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(255) NULL,
  `row_no` INT NULL,
  `formula` LONGTEXT NULL,
  `remark` LONGTEXT NULL,
  `category` INT NULL,
  `current_amount` DECIMAL(24,6) NULL,
  `year_amount` DECIMAL(24,6) NULL,
  `from_period` INT NULL,
  `editable` BIT(1) NOT NULL DEFAULT b'0',
  `account_set_id` BIGINT NULL,
  `sort` INT NULL,
  `to_period` INT NULL,
  `type` INT NULL,
  `level` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_account_set_id (tenant_id,`account_set_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-fms/src/main/java/cn/iocoder/yudao/module/fms/dal/dataobject/report/cashflow/FmsCashFlowStatementConfigDO.java
CREATE TABLE IF NOT EXISTS `fms_cash_flow_statement_config` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(255) NULL,
  `row_no` INT NULL,
  `formula` LONGTEXT NULL,
  `remark` LONGTEXT NULL,
  `editable` BIT(1) NOT NULL DEFAULT b'0',
  `sort` INT NULL,
  `category` INT NULL,
  `account_set_id` BIGINT NULL,
  `level` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_account_set_id (tenant_id,`account_set_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-fms/src/main/java/cn/iocoder/yudao/module/fms/dal/dataobject/report/cashflow/FmsCashFlowStatementReportDO.java
CREATE TABLE IF NOT EXISTS `fms_cash_flow_statement_report` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `from_period` INT NULL,
  `name` VARCHAR(255) NULL,
  `row_no` INT NULL,
  `formula` LONGTEXT NULL,
  `remark` LONGTEXT NULL,
  `editable` BIT(1) NOT NULL DEFAULT b'0',
  `current_amount` DECIMAL(24,6) NULL,
  `year_amount` DECIMAL(24,6) NULL,
  `sort` INT NULL,
  `category` INT NULL,
  `account_set_id` BIGINT NULL,
  `to_period` INT NULL,
  `type` INT NULL,
  `level` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_account_set_id (tenant_id,`account_set_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-fms/src/main/java/cn/iocoder/yudao/module/fms/dal/dataobject/report/FmsReportTemplateDO.java
CREATE TABLE IF NOT EXISTS `fms_report_template` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(255) NULL,
  `row_no` INT NULL,
  `formula` LONGTEXT NULL,
  `remark` LONGTEXT NULL,
  `editable` BIT(1) NOT NULL DEFAULT b'0',
  `sort` INT NULL,
  `row_id` INT NULL,
  `type` INT NULL,
  `category` INT NULL,
  `level` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_row_id (tenant_id,`row_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-fms/src/main/java/cn/iocoder/yudao/module/fms/dal/dataobject/report/income/FmsIncomeStatementConfigDO.java
CREATE TABLE IF NOT EXISTS `fms_income_statement_config` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(255) NULL,
  `row_no` INT NULL,
  `formula` LONGTEXT NULL,
  `sort` INT NULL,
  `editable` BIT(1) NOT NULL DEFAULT b'0',
  `account_set_id` BIGINT NULL,
  `level` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_account_set_id (tenant_id,`account_set_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-fms/src/main/java/cn/iocoder/yudao/module/fms/dal/dataobject/report/income/FmsIncomeStatementReportDO.java
CREATE TABLE IF NOT EXISTS `fms_income_statement_report` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `type` INT NULL,
  `from_period` INT NULL,
  `to_period` INT NULL,
  `name` VARCHAR(255) NULL,
  `row_no` INT NULL,
  `formula` LONGTEXT NULL,
  `sort` INT NULL,
  `editable` BIT(1) NOT NULL DEFAULT b'0',
  `current_amount` DECIMAL(24,6) NULL,
  `year_amount` DECIMAL(24,6) NULL,
  `account_set_id` BIGINT NULL,
  `level` INT NULL,
  `settled` BIT(1) NOT NULL DEFAULT b'0',
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_account_set_id (tenant_id,`account_set_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-fms/src/main/java/cn/iocoder/yudao/module/fms/dal/dataobject/voucher/FmsVoucherDO.java
CREATE TABLE IF NOT EXISTS `fms_voucher` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `voucher_word_id` BIGINT NULL,
  `voucher_number` INT NULL,
  `voucher_time` DATETIME(3) NULL,
  `attachment_urls` LONGTEXT NULL,
  `attachment_count` INT NULL,
  `debit_amount` DECIMAL(24,6) NULL,
  `credit_amount` DECIMAL(24,6) NULL,
  `total` DECIMAL(24,6) NULL,
  `status` INT NULL,
  `reviewer_user_id` BIGINT NULL,
  `account_set_id` BIGINT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_account_set_id (tenant_id,`account_set_id`,deleted),
  KEY idx_reviewer_user_id (tenant_id,`reviewer_user_id`,deleted),
  KEY idx_voucher_word_id (tenant_id,`voucher_word_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-fms/src/main/java/cn/iocoder/yudao/module/fms/dal/dataobject/voucher/FmsVoucherEntryDO.java
CREATE TABLE IF NOT EXISTS `fms_voucher_entry` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `digest` LONGTEXT NULL,
  `subject_name` VARCHAR(255) NULL,
  `quantity` DECIMAL(24,6) NULL,
  `debit_amount` DECIMAL(24,6) NULL,
  `credit_amount` DECIMAL(24,6) NULL,
  `voucher_id` BIGINT NULL,
  `subject_code` VARCHAR(255) NULL,
  `sort` INT NULL,
  `subject_id` BIGINT NULL,
  `account_set_id` BIGINT NULL,
  `unit_price` DECIMAL(24,6) NULL,
  `assist_combination_id` BIGINT NULL,
  `auxiliaries` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_account_set_id (tenant_id,`account_set_id`,deleted),
  KEY idx_assist_combination_id (tenant_id,`assist_combination_id`,deleted),
  KEY idx_subject_id (tenant_id,`subject_id`,deleted),
  KEY idx_voucher_id (tenant_id,`voucher_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-wms/src/main/java/cn/iocoder/yudao/module/wms/dal/dataobject/inventory/WmsInventoryDO.java
CREATE TABLE IF NOT EXISTS `wms_inventory` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `sku_id` BIGINT NULL,
  `warehouse_id` BIGINT NULL,
  `quantity` DECIMAL(24,6) NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_sku_id (tenant_id,`sku_id`,deleted),
  KEY idx_warehouse_id (tenant_id,`warehouse_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-wms/src/main/java/cn/iocoder/yudao/module/wms/dal/dataobject/inventory/WmsInventoryHistoryDO.java
CREATE TABLE IF NOT EXISTS `wms_inventory_history` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `warehouse_id` BIGINT NULL,
  `sku_id` BIGINT NULL,
  `quantity` DECIMAL(24,6) NULL,
  `before_quantity` DECIMAL(24,6) NULL,
  `after_quantity` DECIMAL(24,6) NULL,
  `price` DECIMAL(24,6) NULL,
  `total_price` DECIMAL(24,6) NULL,
  `remark` LONGTEXT NULL,
  `order_id` BIGINT NULL,
  `order_no` VARCHAR(255) NULL,
  `order_type` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_order_id (tenant_id,`order_id`,deleted),
  KEY idx_sku_id (tenant_id,`sku_id`,deleted),
  KEY idx_warehouse_id (tenant_id,`warehouse_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-wms/src/main/java/cn/iocoder/yudao/module/wms/dal/dataobject/md/item/WmsItemBrandDO.java
CREATE TABLE IF NOT EXISTS `wms_item_brand` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `code` VARCHAR(255) NULL,
  `name` VARCHAR(255) NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-wms/src/main/java/cn/iocoder/yudao/module/wms/dal/dataobject/md/item/WmsItemCategoryDO.java
CREATE TABLE IF NOT EXISTS `wms_item_category` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `parent_id` BIGINT NULL,
  `code` VARCHAR(255) NULL,
  `name` VARCHAR(255) NULL,
  `sort` INT NULL,
  `status` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_parent_id (tenant_id,`parent_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-wms/src/main/java/cn/iocoder/yudao/module/wms/dal/dataobject/md/item/WmsItemDO.java
CREATE TABLE IF NOT EXISTS `wms_item` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `code` VARCHAR(255) NULL,
  `name` VARCHAR(255) NULL,
  `unit` LONGTEXT NULL,
  `category_id` BIGINT NULL,
  `brand_id` BIGINT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_brand_id (tenant_id,`brand_id`,deleted),
  KEY idx_category_id (tenant_id,`category_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-wms/src/main/java/cn/iocoder/yudao/module/wms/dal/dataobject/md/item/WmsItemSkuDO.java
CREATE TABLE IF NOT EXISTS `wms_item_sku` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(255) NULL,
  `item_id` BIGINT NULL,
  `bar_code` VARCHAR(255) NULL,
  `code` VARCHAR(255) NULL,
  `length` DECIMAL(24,6) NULL,
  `width` DECIMAL(24,6) NULL,
  `height` DECIMAL(24,6) NULL,
  `gross_weight` DECIMAL(24,6) NULL,
  `net_weight` DECIMAL(24,6) NULL,
  `cost_price` DECIMAL(24,6) NULL,
  `selling_price` DECIMAL(24,6) NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_item_id (tenant_id,`item_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-wms/src/main/java/cn/iocoder/yudao/module/wms/dal/dataobject/md/merchant/WmsMerchantDO.java
CREATE TABLE IF NOT EXISTS `wms_merchant` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `code` VARCHAR(255) NULL,
  `name` VARCHAR(255) NULL,
  `type` INT NULL,
  `level` LONGTEXT NULL,
  `bank_name` VARCHAR(255) NULL,
  `bank_account` LONGTEXT NULL,
  `address` LONGTEXT NULL,
  `mobile` VARCHAR(255) NULL,
  `telephone` LONGTEXT NULL,
  `contact` LONGTEXT NULL,
  `email` VARCHAR(255) NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-wms/src/main/java/cn/iocoder/yudao/module/wms/dal/dataobject/md/warehouse/WmsWarehouseDO.java
CREATE TABLE IF NOT EXISTS `wms_warehouse` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `code` VARCHAR(255) NULL,
  `name` VARCHAR(255) NULL,
  `remark` LONGTEXT NULL,
  `sort` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-wms/src/main/java/cn/iocoder/yudao/module/wms/dal/dataobject/order/check/WmsCheckOrderDetailDO.java
CREATE TABLE IF NOT EXISTS `wms_check_order_detail` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `order_id` BIGINT NULL,
  `sku_id` BIGINT NULL,
  `warehouse_id` BIGINT NULL,
  `inventory_id` BIGINT NULL,
  `receipt_time` DATETIME(3) NULL,
  `quantity` DECIMAL(24,6) NULL,
  `check_quantity` DECIMAL(24,6) NULL,
  `price` DECIMAL(24,6) NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_inventory_id (tenant_id,`inventory_id`,deleted),
  KEY idx_order_id (tenant_id,`order_id`,deleted),
  KEY idx_sku_id (tenant_id,`sku_id`,deleted),
  KEY idx_warehouse_id (tenant_id,`warehouse_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-wms/src/main/java/cn/iocoder/yudao/module/wms/dal/dataobject/order/check/WmsCheckOrderDO.java
CREATE TABLE IF NOT EXISTS `wms_check_order` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `no` VARCHAR(255) NULL,
  `order_time` DATETIME(3) NULL,
  `status` INT NULL,
  `remark` LONGTEXT NULL,
  `warehouse_id` BIGINT NULL,
  `total_quantity` DECIMAL(24,6) NULL,
  `total_price` DECIMAL(24,6) NULL,
  `actual_price` DECIMAL(24,6) NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_warehouse_id (tenant_id,`warehouse_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-wms/src/main/java/cn/iocoder/yudao/module/wms/dal/dataobject/order/movement/WmsMovementOrderDetailDO.java
CREATE TABLE IF NOT EXISTS `wms_movement_order_detail` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `order_id` BIGINT NULL,
  `sku_id` BIGINT NULL,
  `source_warehouse_id` BIGINT NULL,
  `target_warehouse_id` BIGINT NULL,
  `quantity` DECIMAL(24,6) NULL,
  `price` DECIMAL(24,6) NULL,
  `total_price` DECIMAL(24,6) NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_order_id (tenant_id,`order_id`,deleted),
  KEY idx_sku_id (tenant_id,`sku_id`,deleted),
  KEY idx_source_warehouse_id (tenant_id,`source_warehouse_id`,deleted),
  KEY idx_target_warehouse_id (tenant_id,`target_warehouse_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-wms/src/main/java/cn/iocoder/yudao/module/wms/dal/dataobject/order/movement/WmsMovementOrderDO.java
CREATE TABLE IF NOT EXISTS `wms_movement_order` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `no` VARCHAR(255) NULL,
  `order_time` DATETIME(3) NULL,
  `status` INT NULL,
  `remark` LONGTEXT NULL,
  `source_warehouse_id` BIGINT NULL,
  `target_warehouse_id` BIGINT NULL,
  `total_quantity` DECIMAL(24,6) NULL,
  `total_price` DECIMAL(24,6) NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_source_warehouse_id (tenant_id,`source_warehouse_id`,deleted),
  KEY idx_target_warehouse_id (tenant_id,`target_warehouse_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-wms/src/main/java/cn/iocoder/yudao/module/wms/dal/dataobject/order/receipt/WmsReceiptOrderDetailDO.java
CREATE TABLE IF NOT EXISTS `wms_receipt_order_detail` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `order_id` BIGINT NULL,
  `sku_id` BIGINT NULL,
  `warehouse_id` BIGINT NULL,
  `quantity` DECIMAL(24,6) NULL,
  `price` DECIMAL(24,6) NULL,
  `total_price` DECIMAL(24,6) NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_order_id (tenant_id,`order_id`,deleted),
  KEY idx_sku_id (tenant_id,`sku_id`,deleted),
  KEY idx_warehouse_id (tenant_id,`warehouse_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-wms/src/main/java/cn/iocoder/yudao/module/wms/dal/dataobject/order/receipt/WmsReceiptOrderDO.java
CREATE TABLE IF NOT EXISTS `wms_receipt_order` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `no` VARCHAR(255) NULL,
  `type` INT NULL,
  `order_time` DATETIME(3) NULL,
  `status` INT NULL,
  `biz_order_no` VARCHAR(255) NULL,
  `merchant_id` BIGINT NULL,
  `remark` LONGTEXT NULL,
  `warehouse_id` BIGINT NULL,
  `total_quantity` DECIMAL(24,6) NULL,
  `total_price` DECIMAL(24,6) NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_merchant_id (tenant_id,`merchant_id`,deleted),
  KEY idx_warehouse_id (tenant_id,`warehouse_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-wms/src/main/java/cn/iocoder/yudao/module/wms/dal/dataobject/order/shipment/WmsShipmentOrderDetailDO.java
CREATE TABLE IF NOT EXISTS `wms_shipment_order_detail` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `order_id` BIGINT NULL,
  `sku_id` BIGINT NULL,
  `warehouse_id` BIGINT NULL,
  `quantity` DECIMAL(24,6) NULL,
  `price` DECIMAL(24,6) NULL,
  `total_price` DECIMAL(24,6) NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_order_id (tenant_id,`order_id`,deleted),
  KEY idx_sku_id (tenant_id,`sku_id`,deleted),
  KEY idx_warehouse_id (tenant_id,`warehouse_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-wms/src/main/java/cn/iocoder/yudao/module/wms/dal/dataobject/order/shipment/WmsShipmentOrderDO.java
CREATE TABLE IF NOT EXISTS `wms_shipment_order` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `no` VARCHAR(255) NULL,
  `type` INT NULL,
  `order_time` DATETIME(3) NULL,
  `status` INT NULL,
  `biz_order_no` VARCHAR(255) NULL,
  `merchant_id` BIGINT NULL,
  `remark` LONGTEXT NULL,
  `warehouse_id` BIGINT NULL,
  `total_quantity` DECIMAL(24,6) NULL,
  `total_price` DECIMAL(24,6) NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_merchant_id (tenant_id,`merchant_id`,deleted),
  KEY idx_warehouse_id (tenant_id,`warehouse_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/cal/holiday/MesCalHolidayDO.java
CREATE TABLE IF NOT EXISTS `mes_cal_holiday` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `day` DATETIME(3) NULL,
  `type` INT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/cal/plan/MesCalPlanDO.java
CREATE TABLE IF NOT EXISTS `mes_cal_plan` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `code` VARCHAR(255) NULL,
  `name` VARCHAR(255) NULL,
  `calendar_type` INT NULL,
  `start_date` DATETIME(3) NULL,
  `end_date` DATETIME(3) NULL,
  `shift_type` INT NULL,
  `shift_method` INT NULL,
  `shift_count` INT NULL,
  `status` INT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/cal/plan/MesCalPlanShiftDO.java
CREATE TABLE IF NOT EXISTS `mes_cal_plan_shift` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `plan_id` BIGINT NULL,
  `sort` INT NULL,
  `name` VARCHAR(255) NULL,
  `start_time` LONGTEXT NULL,
  `end_time` LONGTEXT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_plan_id (tenant_id,`plan_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/cal/plan/MesCalPlanTeamDO.java
CREATE TABLE IF NOT EXISTS `mes_cal_plan_team` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `plan_id` BIGINT NULL,
  `team_id` BIGINT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_plan_id (tenant_id,`plan_id`,deleted),
  KEY idx_team_id (tenant_id,`team_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/cal/team/MesCalTeamDO.java
CREATE TABLE IF NOT EXISTS `mes_cal_team` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `code` VARCHAR(255) NULL,
  `name` VARCHAR(255) NULL,
  `calendar_type` INT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/cal/team/MesCalTeamMemberDO.java
CREATE TABLE IF NOT EXISTS `mes_cal_team_member` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `team_id` BIGINT NULL,
  `user_id` BIGINT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_team_id (tenant_id,`team_id`,deleted),
  KEY idx_user_id (tenant_id,`user_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/cal/team/MesCalTeamShiftDO.java
CREATE TABLE IF NOT EXISTS `mes_cal_team_shift` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `plan_id` BIGINT NULL,
  `team_id` BIGINT NULL,
  `shift_id` BIGINT NULL,
  `day` DATETIME(3) NULL,
  `sort` INT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_plan_id (tenant_id,`plan_id`,deleted),
  KEY idx_shift_id (tenant_id,`shift_id`,deleted),
  KEY idx_team_id (tenant_id,`team_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/dv/checkplan/MesDvCheckPlanDO.java
CREATE TABLE IF NOT EXISTS `mes_dv_check_plan` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `code` VARCHAR(255) NULL,
  `name` VARCHAR(255) NULL,
  `type` INT NULL,
  `start_date` DATETIME(3) NULL,
  `end_date` DATETIME(3) NULL,
  `cycle_type` INT NULL,
  `cycle_count` INT NULL,
  `status` INT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/dv/checkplan/MesDvCheckPlanMachineryDO.java
CREATE TABLE IF NOT EXISTS `mes_dv_check_plan_machinery` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `plan_id` BIGINT NULL,
  `machinery_id` BIGINT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_machinery_id (tenant_id,`machinery_id`,deleted),
  KEY idx_plan_id (tenant_id,`plan_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/dv/checkplan/MesDvCheckPlanSubjectDO.java
CREATE TABLE IF NOT EXISTS `mes_dv_check_plan_subject` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `plan_id` BIGINT NULL,
  `subject_id` BIGINT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_plan_id (tenant_id,`plan_id`,deleted),
  KEY idx_subject_id (tenant_id,`subject_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/dv/checkrecord/MesDvCheckRecordDO.java
CREATE TABLE IF NOT EXISTS `mes_dv_check_record` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `plan_id` BIGINT NULL,
  `machinery_id` BIGINT NULL,
  `check_time` DATETIME(3) NULL,
  `user_id` BIGINT NULL,
  `status` INT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_machinery_id (tenant_id,`machinery_id`,deleted),
  KEY idx_plan_id (tenant_id,`plan_id`,deleted),
  KEY idx_user_id (tenant_id,`user_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/dv/checkrecord/MesDvCheckRecordLineDO.java
CREATE TABLE IF NOT EXISTS `mes_dv_check_record_line` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `record_id` BIGINT NULL,
  `subject_id` BIGINT NULL,
  `check_status` INT NULL,
  `check_result` LONGTEXT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_record_id (tenant_id,`record_id`,deleted),
  KEY idx_subject_id (tenant_id,`subject_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/dv/machinery/MesDvMachineryDO.java
CREATE TABLE IF NOT EXISTS `mes_dv_machinery` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `code` VARCHAR(255) NULL,
  `name` VARCHAR(255) NULL,
  `brand` LONGTEXT NULL,
  `specification` LONGTEXT NULL,
  `machinery_type_id` BIGINT NULL,
  `workshop_id` BIGINT NULL,
  `status` INT NULL,
  `last_mainten_time` DATETIME(3) NULL,
  `last_check_time` DATETIME(3) NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_machinery_type_id (tenant_id,`machinery_type_id`,deleted),
  KEY idx_workshop_id (tenant_id,`workshop_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/dv/machinery/MesDvMachineryTypeDO.java
CREATE TABLE IF NOT EXISTS `mes_dv_machinery_type` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `code` VARCHAR(255) NULL,
  `name` VARCHAR(255) NULL,
  `parent_id` BIGINT NULL,
  `status` INT NULL,
  `sort` INT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_parent_id (tenant_id,`parent_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/dv/maintenrecord/MesDvMaintenRecordDO.java
CREATE TABLE IF NOT EXISTS `mes_dv_mainten_record` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `plan_id` BIGINT NULL,
  `machinery_id` BIGINT NULL,
  `mainten_time` DATETIME(3) NULL,
  `user_id` BIGINT NULL,
  `status` INT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_machinery_id (tenant_id,`machinery_id`,deleted),
  KEY idx_plan_id (tenant_id,`plan_id`,deleted),
  KEY idx_user_id (tenant_id,`user_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/dv/maintenrecord/MesDvMaintenRecordLineDO.java
CREATE TABLE IF NOT EXISTS `mes_dv_mainten_record_line` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `record_id` BIGINT NULL,
  `subject_id` BIGINT NULL,
  `status` INT NULL,
  `result` LONGTEXT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_record_id (tenant_id,`record_id`,deleted),
  KEY idx_subject_id (tenant_id,`subject_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/dv/repair/MesDvRepairDO.java
CREATE TABLE IF NOT EXISTS `mes_dv_repair` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `code` VARCHAR(255) NULL,
  `name` VARCHAR(255) NULL,
  `machinery_id` BIGINT NULL,
  `require_date` DATETIME(3) NULL,
  `finish_date` DATETIME(3) NULL,
  `confirm_date` DATETIME(3) NULL,
  `result` INT NULL,
  `accepted_user_id` BIGINT NULL,
  `confirm_user_id` BIGINT NULL,
  `source_doc_type` INT NULL,
  `source_doc_id` BIGINT NULL,
  `source_doc_code` VARCHAR(255) NULL,
  `status` INT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_accepted_user_id (tenant_id,`accepted_user_id`,deleted),
  KEY idx_confirm_user_id (tenant_id,`confirm_user_id`,deleted),
  KEY idx_machinery_id (tenant_id,`machinery_id`,deleted),
  KEY idx_source_doc_id (tenant_id,`source_doc_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/dv/repair/MesDvRepairLineDO.java
CREATE TABLE IF NOT EXISTS `mes_dv_repair_line` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `repair_id` BIGINT NULL,
  `subject_id` BIGINT NULL,
  `malfunction` LONGTEXT NULL,
  `malfunction_url` LONGTEXT NULL,
  `description` LONGTEXT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_repair_id (tenant_id,`repair_id`,deleted),
  KEY idx_subject_id (tenant_id,`subject_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/dv/subject/MesDvSubjectDO.java
CREATE TABLE IF NOT EXISTS `mes_dv_subject` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `code` VARCHAR(255) NULL,
  `name` VARCHAR(255) NULL,
  `type` INT NULL,
  `content` LONGTEXT NULL,
  `standard` LONGTEXT NULL,
  `status` INT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/md/autocode/MesMdAutoCodePartDO.java
CREATE TABLE IF NOT EXISTS `mes_md_auto_code_part` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `rule_id` BIGINT NULL,
  `sort` INT NULL,
  `type` INT NULL,
  `length` INT NULL,
  `date_format` LONGTEXT NULL,
  `fix_character` LONGTEXT NULL,
  `serial_start_no` INT NULL,
  `serial_step` INT NULL,
  `cycle_flag` BIT(1) NOT NULL DEFAULT b'0',
  `cycle_method` INT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_rule_id (tenant_id,`rule_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/md/autocode/MesMdAutoCodeRecordDO.java
CREATE TABLE IF NOT EXISTS `mes_md_auto_code_record` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `rule_id` BIGINT NULL,
  `result` LONGTEXT NULL,
  `serial_no` BIGINT NULL,
  `input_char` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_rule_id (tenant_id,`rule_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/md/autocode/MesMdAutoCodeRuleDO.java
CREATE TABLE IF NOT EXISTS `mes_md_auto_code_rule` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `code` VARCHAR(255) NULL,
  `name` VARCHAR(255) NULL,
  `description` LONGTEXT NULL,
  `max_length` INT NULL,
  `padded` BIT(1) NOT NULL DEFAULT b'0',
  `padded_char` LONGTEXT NULL,
  `padded_method` INT NULL,
  `status` INT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/md/client/MesMdClientDO.java
CREATE TABLE IF NOT EXISTS `mes_md_client` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `code` VARCHAR(255) NULL,
  `name` VARCHAR(255) NULL,
  `nickname` VARCHAR(255) NULL,
  `english_name` VARCHAR(255) NULL,
  `description` LONGTEXT NULL,
  `logo` LONGTEXT NULL,
  `type` INT NULL,
  `address` LONGTEXT NULL,
  `website` LONGTEXT NULL,
  `email` VARCHAR(255) NULL,
  `telephone` LONGTEXT NULL,
  `contact1_name` VARCHAR(255) NULL,
  `contact1_telephone` LONGTEXT NULL,
  `contact1_email` LONGTEXT NULL,
  `contact2_name` VARCHAR(255) NULL,
  `contact2_telephone` LONGTEXT NULL,
  `contact2_email` LONGTEXT NULL,
  `credit_code` VARCHAR(255) NULL,
  `status` INT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/md/item/MesMdItemBatchConfigDO.java
CREATE TABLE IF NOT EXISTS `mes_md_item_batch_config` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `item_id` BIGINT NULL,
  `produce_date_flag` BIT(1) NOT NULL DEFAULT b'0',
  `expire_date_flag` BIT(1) NOT NULL DEFAULT b'0',
  `receipt_date_flag` BIT(1) NOT NULL DEFAULT b'0',
  `vendor_flag` BIT(1) NOT NULL DEFAULT b'0',
  `client_flag` BIT(1) NOT NULL DEFAULT b'0',
  `sales_order_code_flag` BIT(1) NOT NULL DEFAULT b'0',
  `purchase_order_code_flag` BIT(1) NOT NULL DEFAULT b'0',
  `work_order_flag` BIT(1) NOT NULL DEFAULT b'0',
  `task_flag` BIT(1) NOT NULL DEFAULT b'0',
  `workstation_flag` BIT(1) NOT NULL DEFAULT b'0',
  `tool_flag` BIT(1) NOT NULL DEFAULT b'0',
  `mold_flag` BIT(1) NOT NULL DEFAULT b'0',
  `lot_number_flag` BIT(1) NOT NULL DEFAULT b'0',
  `quality_status_flag` BIT(1) NOT NULL DEFAULT b'0',
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_item_id (tenant_id,`item_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/md/item/MesMdItemDO.java
CREATE TABLE IF NOT EXISTS `mes_md_item` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `code` VARCHAR(255) NULL,
  `name` VARCHAR(255) NULL,
  `specification` LONGTEXT NULL,
  `unit_measure_id` BIGINT NULL,
  `item_type_id` BIGINT NULL,
  `status` INT NULL,
  `safe_stock_flag` BIT(1) NOT NULL DEFAULT b'0',
  `min_stock` DECIMAL(24,6) NULL,
  `max_stock` DECIMAL(24,6) NULL,
  `high_value` BIT(1) NOT NULL DEFAULT b'0',
  `batch_flag` BIT(1) NOT NULL DEFAULT b'0',
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_item_type_id (tenant_id,`item_type_id`,deleted),
  KEY idx_unit_measure_id (tenant_id,`unit_measure_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/md/item/MesMdItemTypeDO.java
CREATE TABLE IF NOT EXISTS `mes_md_item_type` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `code` VARCHAR(255) NULL,
  `name` VARCHAR(255) NULL,
  `parent_id` BIGINT NULL,
  `item_or_product` LONGTEXT NULL,
  `sort` INT NULL,
  `status` INT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_parent_id (tenant_id,`parent_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/md/item/MesMdProductBomDO.java
CREATE TABLE IF NOT EXISTS `mes_md_product_bom` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `item_id` BIGINT NULL,
  `bom_item_id` BIGINT NULL,
  `quantity` DECIMAL(24,6) NULL,
  `status` INT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_bom_item_id (tenant_id,`bom_item_id`,deleted),
  KEY idx_item_id (tenant_id,`item_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/md/item/MesMdProductSipDO.java
CREATE TABLE IF NOT EXISTS `mes_md_product_sip` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `item_id` BIGINT NULL,
  `sort` INT NULL,
  `process_id` BIGINT NULL,
  `title` VARCHAR(255) NULL,
  `description` LONGTEXT NULL,
  `url` LONGTEXT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_item_id (tenant_id,`item_id`,deleted),
  KEY idx_process_id (tenant_id,`process_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/md/item/MesMdProductSopDO.java
CREATE TABLE IF NOT EXISTS `mes_md_product_sop` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `item_id` BIGINT NULL,
  `sort` INT NULL,
  `process_id` BIGINT NULL,
  `title` VARCHAR(255) NULL,
  `description` LONGTEXT NULL,
  `url` LONGTEXT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_item_id (tenant_id,`item_id`,deleted),
  KEY idx_process_id (tenant_id,`process_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/md/unitmeasure/MesMdUnitMeasureDO.java
CREATE TABLE IF NOT EXISTS `mes_md_unit_measure` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `code` VARCHAR(255) NULL,
  `name` VARCHAR(255) NULL,
  `primary_flag` BIT(1) NOT NULL DEFAULT b'0',
  `primary_id` BIGINT NULL,
  `change_rate` DECIMAL(24,6) NULL,
  `status` INT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_primary_id (tenant_id,`primary_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/md/vendor/MesMdVendorDO.java
CREATE TABLE IF NOT EXISTS `mes_md_vendor` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `code` VARCHAR(255) NULL,
  `name` VARCHAR(255) NULL,
  `nickname` VARCHAR(255) NULL,
  `english_name` VARCHAR(255) NULL,
  `description` LONGTEXT NULL,
  `logo` LONGTEXT NULL,
  `level` LONGTEXT NULL,
  `score` INT NULL,
  `address` LONGTEXT NULL,
  `website` LONGTEXT NULL,
  `email` VARCHAR(255) NULL,
  `telephone` LONGTEXT NULL,
  `contact1_name` VARCHAR(255) NULL,
  `contact1_telephone` LONGTEXT NULL,
  `contact1_email` LONGTEXT NULL,
  `contact2_name` VARCHAR(255) NULL,
  `contact2_telephone` LONGTEXT NULL,
  `contact2_email` LONGTEXT NULL,
  `credit_code` VARCHAR(255) NULL,
  `status` INT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/md/workstation/MesMdWorkshopDO.java
CREATE TABLE IF NOT EXISTS `mes_md_workshop` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `code` VARCHAR(255) NULL,
  `name` VARCHAR(255) NULL,
  `area` DECIMAL(24,6) NULL,
  `charge_user_id` BIGINT NULL,
  `status` INT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_charge_user_id (tenant_id,`charge_user_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/md/workstation/MesMdWorkstationDO.java
CREATE TABLE IF NOT EXISTS `mes_md_workstation` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `code` VARCHAR(255) NULL,
  `name` VARCHAR(255) NULL,
  `address` LONGTEXT NULL,
  `workshop_id` BIGINT NULL,
  `process_id` BIGINT NULL,
  `warehouse_id` BIGINT NULL,
  `location_id` BIGINT NULL,
  `area_id` BIGINT NULL,
  `status` INT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_area_id (tenant_id,`area_id`,deleted),
  KEY idx_location_id (tenant_id,`location_id`,deleted),
  KEY idx_process_id (tenant_id,`process_id`,deleted),
  KEY idx_warehouse_id (tenant_id,`warehouse_id`,deleted),
  KEY idx_workshop_id (tenant_id,`workshop_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/md/workstation/MesMdWorkstationMachineDO.java
CREATE TABLE IF NOT EXISTS `mes_md_workstation_machine` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `workstation_id` BIGINT NULL,
  `machinery_id` BIGINT NULL,
  `quantity` INT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_machinery_id (tenant_id,`machinery_id`,deleted),
  KEY idx_workstation_id (tenant_id,`workstation_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/md/workstation/MesMdWorkstationToolDO.java
CREATE TABLE IF NOT EXISTS `mes_md_workstation_tool` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `workstation_id` BIGINT NULL,
  `tool_type_id` BIGINT NULL,
  `quantity` INT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_tool_type_id (tenant_id,`tool_type_id`,deleted),
  KEY idx_workstation_id (tenant_id,`workstation_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/md/workstation/MesMdWorkstationWorkerDO.java
CREATE TABLE IF NOT EXISTS `mes_md_workstation_worker` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `workstation_id` BIGINT NULL,
  `post_id` BIGINT NULL,
  `quantity` INT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_post_id (tenant_id,`post_id`,deleted),
  KEY idx_workstation_id (tenant_id,`workstation_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/pro/andon/MesProAndonConfigDO.java
CREATE TABLE IF NOT EXISTS `mes_pro_andon_config` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `reason` LONGTEXT NULL,
  `level` INT NULL,
  `handler_role_id` BIGINT NULL,
  `handler_user_id` BIGINT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_handler_role_id (tenant_id,`handler_role_id`,deleted),
  KEY idx_handler_user_id (tenant_id,`handler_user_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/pro/andon/MesProAndonRecordDO.java
CREATE TABLE IF NOT EXISTS `mes_pro_andon_record` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `config_id` BIGINT NULL,
  `workstation_id` BIGINT NULL,
  `user_id` BIGINT NULL,
  `work_order_id` BIGINT NULL,
  `process_id` BIGINT NULL,
  `reason` LONGTEXT NULL,
  `level` INT NULL,
  `status` INT NULL,
  `handle_time` DATETIME(3) NULL,
  `handler_user_id` BIGINT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_config_id (tenant_id,`config_id`,deleted),
  KEY idx_handler_user_id (tenant_id,`handler_user_id`,deleted),
  KEY idx_process_id (tenant_id,`process_id`,deleted),
  KEY idx_user_id (tenant_id,`user_id`,deleted),
  KEY idx_work_order_id (tenant_id,`work_order_id`,deleted),
  KEY idx_workstation_id (tenant_id,`workstation_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/pro/card/MesProCardDO.java
CREATE TABLE IF NOT EXISTS `mes_pro_card` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `code` VARCHAR(255) NULL,
  `work_order_id` BIGINT NULL,
  `item_id` BIGINT NULL,
  `batch_code` VARCHAR(255) NULL,
  `transfered_quantity` DECIMAL(24,6) NULL,
  `status` INT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_item_id (tenant_id,`item_id`,deleted),
  KEY idx_work_order_id (tenant_id,`work_order_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/pro/card/MesProCardProcessDO.java
CREATE TABLE IF NOT EXISTS `mes_pro_card_process` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `card_id` BIGINT NULL,
  `sort` INT NULL,
  `process_id` BIGINT NULL,
  `input_time` DATETIME(3) NULL,
  `output_time` DATETIME(3) NULL,
  `input_quantity` DECIMAL(24,6) NULL,
  `output_quantity` DECIMAL(24,6) NULL,
  `unqualified_quantity` DECIMAL(24,6) NULL,
  `workstation_id` BIGINT NULL,
  `user_id` BIGINT NULL,
  `ipqc_id` BIGINT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_card_id (tenant_id,`card_id`,deleted),
  KEY idx_ipqc_id (tenant_id,`ipqc_id`,deleted),
  KEY idx_process_id (tenant_id,`process_id`,deleted),
  KEY idx_user_id (tenant_id,`user_id`,deleted),
  KEY idx_workstation_id (tenant_id,`workstation_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/pro/feedback/MesProFeedbackDO.java
CREATE TABLE IF NOT EXISTS `mes_pro_feedback` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `code` VARCHAR(255) NULL,
  `type` INT NULL,
  `channel` LONGTEXT NULL,
  `feedback_time` DATETIME(3) NULL,
  `workstation_id` BIGINT NULL,
  `route_id` BIGINT NULL,
  `process_id` BIGINT NULL,
  `work_order_id` BIGINT NULL,
  `task_id` BIGINT NULL,
  `item_id` BIGINT NULL,
  `expire_date` DATETIME(3) NULL,
  `lot_number` LONGTEXT NULL,
  `scheduled_quantity` DECIMAL(24,6) NULL,
  `feedback_quantity` DECIMAL(24,6) NULL,
  `qualified_quantity` DECIMAL(24,6) NULL,
  `unqualified_quantity` DECIMAL(24,6) NULL,
  `uncheck_quantity` DECIMAL(24,6) NULL,
  `labor_scrap_quantity` DECIMAL(24,6) NULL,
  `material_scrap_quantity` DECIMAL(24,6) NULL,
  `other_scrap_quantity` DECIMAL(24,6) NULL,
  `feedback_user_id` BIGINT NULL,
  `approve_user_id` BIGINT NULL,
  `status` INT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_approve_user_id (tenant_id,`approve_user_id`,deleted),
  KEY idx_feedback_user_id (tenant_id,`feedback_user_id`,deleted),
  KEY idx_item_id (tenant_id,`item_id`,deleted),
  KEY idx_process_id (tenant_id,`process_id`,deleted),
  KEY idx_route_id (tenant_id,`route_id`,deleted),
  KEY idx_task_id (tenant_id,`task_id`,deleted),
  KEY idx_work_order_id (tenant_id,`work_order_id`,deleted),
  KEY idx_workstation_id (tenant_id,`workstation_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/pro/process/MesProProcessContentDO.java
CREATE TABLE IF NOT EXISTS `mes_pro_process_content` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `process_id` BIGINT NULL,
  `sort` INT NULL,
  `content` LONGTEXT NULL,
  `device` LONGTEXT NULL,
  `material` LONGTEXT NULL,
  `doc_url` LONGTEXT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_process_id (tenant_id,`process_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/pro/process/MesProProcessDO.java
CREATE TABLE IF NOT EXISTS `mes_pro_process` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `code` VARCHAR(255) NULL,
  `name` VARCHAR(255) NULL,
  `attention` LONGTEXT NULL,
  `status` INT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/pro/route/MesProRouteDO.java
CREATE TABLE IF NOT EXISTS `mes_pro_route` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `code` VARCHAR(255) NULL,
  `name` VARCHAR(255) NULL,
  `description` LONGTEXT NULL,
  `status` INT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/pro/route/MesProRouteProcessDO.java
CREATE TABLE IF NOT EXISTS `mes_pro_route_process` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `route_id` BIGINT NULL,
  `process_id` BIGINT NULL,
  `sort` INT NULL,
  `next_process_id` BIGINT NULL,
  `link_type` INT NULL,
  `prepare_time` INT NULL,
  `wait_time` INT NULL,
  `color_code` VARCHAR(255) NULL,
  `key_flag` BIT(1) NOT NULL DEFAULT b'0',
  `check_flag` BIT(1) NOT NULL DEFAULT b'0',
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_next_process_id (tenant_id,`next_process_id`,deleted),
  KEY idx_process_id (tenant_id,`process_id`,deleted),
  KEY idx_route_id (tenant_id,`route_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/pro/route/MesProRouteProductBomDO.java
CREATE TABLE IF NOT EXISTS `mes_pro_route_product_bom` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `route_id` BIGINT NULL,
  `process_id` BIGINT NULL,
  `product_id` BIGINT NULL,
  `item_id` BIGINT NULL,
  `quantity` DECIMAL(24,6) NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_item_id (tenant_id,`item_id`,deleted),
  KEY idx_process_id (tenant_id,`process_id`,deleted),
  KEY idx_product_id (tenant_id,`product_id`,deleted),
  KEY idx_route_id (tenant_id,`route_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/pro/route/MesProRouteProductDO.java
CREATE TABLE IF NOT EXISTS `mes_pro_route_product` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `route_id` BIGINT NULL,
  `item_id` BIGINT NULL,
  `quantity` INT NULL,
  `production_time` DECIMAL(24,6) NULL,
  `time_unit_type` LONGTEXT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_item_id (tenant_id,`item_id`,deleted),
  KEY idx_route_id (tenant_id,`route_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/pro/task/MesProTaskDO.java
CREATE TABLE IF NOT EXISTS `mes_pro_task` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `code` VARCHAR(255) NULL,
  `name` VARCHAR(255) NULL,
  `work_order_id` BIGINT NULL,
  `workstation_id` BIGINT NULL,
  `route_id` BIGINT NULL,
  `process_id` BIGINT NULL,
  `item_id` BIGINT NULL,
  `quantity` DECIMAL(24,6) NULL,
  `produced_quantity` DECIMAL(24,6) NULL,
  `qualify_quantity` DECIMAL(24,6) NULL,
  `unqualify_quantity` DECIMAL(24,6) NULL,
  `changed_quantity` DECIMAL(24,6) NULL,
  `client_id` BIGINT NULL,
  `start_time` DATETIME(3) NULL,
  `duration` INT NULL,
  `end_time` DATETIME(3) NULL,
  `color_code` VARCHAR(255) NULL,
  `finish_date` DATETIME(3) NULL,
  `cancel_date` DATETIME(3) NULL,
  `status` INT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_client_id (tenant_id,`client_id`,deleted),
  KEY idx_item_id (tenant_id,`item_id`,deleted),
  KEY idx_process_id (tenant_id,`process_id`,deleted),
  KEY idx_route_id (tenant_id,`route_id`,deleted),
  KEY idx_work_order_id (tenant_id,`work_order_id`,deleted),
  KEY idx_workstation_id (tenant_id,`workstation_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/pro/task/MesProTaskIssueDO.java
CREATE TABLE IF NOT EXISTS `mes_pro_task_issue` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `task_id` BIGINT NULL,
  `work_order_id` BIGINT NULL,
  `workstation_id` BIGINT NULL,
  `source_doc_type` LONGTEXT NULL,
  `source_doc_id` BIGINT NULL,
  `source_line_id` BIGINT NULL,
  `source_doc_code` VARCHAR(255) NULL,
  `batch_code` VARCHAR(255) NULL,
  `item_id` BIGINT NULL,
  `unit_measure_id` BIGINT NULL,
  `issued_quantity` DECIMAL(24,6) NULL,
  `available_quantity` DECIMAL(24,6) NULL,
  `used_quantity` DECIMAL(24,6) NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_item_id (tenant_id,`item_id`,deleted),
  KEY idx_source_doc_id (tenant_id,`source_doc_id`,deleted),
  KEY idx_source_line_id (tenant_id,`source_line_id`,deleted),
  KEY idx_task_id (tenant_id,`task_id`,deleted),
  KEY idx_unit_measure_id (tenant_id,`unit_measure_id`,deleted),
  KEY idx_work_order_id (tenant_id,`work_order_id`,deleted),
  KEY idx_workstation_id (tenant_id,`workstation_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/pro/workorder/MesProWorkOrderBomDO.java
CREATE TABLE IF NOT EXISTS `mes_pro_work_order_bom` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `work_order_id` BIGINT NULL,
  `item_id` BIGINT NULL,
  `quantity` DECIMAL(24,6) NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_item_id (tenant_id,`item_id`,deleted),
  KEY idx_work_order_id (tenant_id,`work_order_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/pro/workorder/MesProWorkOrderDO.java
CREATE TABLE IF NOT EXISTS `mes_pro_work_order` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `code` VARCHAR(255) NULL,
  `name` VARCHAR(255) NULL,
  `type` INT NULL,
  `order_source_type` INT NULL,
  `order_source_code` VARCHAR(255) NULL,
  `product_id` BIGINT NULL,
  `quantity` DECIMAL(24,6) NULL,
  `quantity_produced` DECIMAL(24,6) NULL,
  `quantity_changed` DECIMAL(24,6) NULL,
  `quantity_scheduled` DECIMAL(24,6) NULL,
  `client_id` BIGINT NULL,
  `vendor_id` BIGINT NULL,
  `batch_code` VARCHAR(255) NULL,
  `request_date` DATETIME(3) NULL,
  `parent_id` BIGINT NULL,
  `finish_date` DATETIME(3) NULL,
  `cancel_date` DATETIME(3) NULL,
  `status` INT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_client_id (tenant_id,`client_id`,deleted),
  KEY idx_parent_id (tenant_id,`parent_id`,deleted),
  KEY idx_product_id (tenant_id,`product_id`,deleted),
  KEY idx_vendor_id (tenant_id,`vendor_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/pro/workrecord/MesProWorkRecordDO.java
CREATE TABLE IF NOT EXISTS `mes_pro_work_record` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `user_id` BIGINT NULL,
  `workstation_id` BIGINT NULL,
  `type` INT NULL,
  `clock_in_time` DATETIME(3) NULL,
  `clock_out_time` DATETIME(3) NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_user_id (tenant_id,`user_id`,deleted),
  KEY idx_workstation_id (tenant_id,`workstation_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/pro/workrecord/MesProWorkRecordLogDO.java
CREATE TABLE IF NOT EXISTS `mes_pro_work_record_log` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `user_id` BIGINT NULL,
  `workstation_id` BIGINT NULL,
  `type` INT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_user_id (tenant_id,`user_id`,deleted),
  KEY idx_workstation_id (tenant_id,`workstation_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/qc/defect/MesQcDefectDO.java
CREATE TABLE IF NOT EXISTS `mes_qc_defect` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `code` VARCHAR(255) NULL,
  `name` VARCHAR(255) NULL,
  `type` INT NULL,
  `level` INT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/qc/defectrecord/MesQcDefectRecordDO.java
CREATE TABLE IF NOT EXISTS `mes_qc_defect_record` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `qc_type` INT NULL,
  `qc_id` BIGINT NULL,
  `line_id` BIGINT NULL,
  `name` VARCHAR(255) NULL,
  `level` INT NULL,
  `quantity` INT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_line_id (tenant_id,`line_id`,deleted),
  KEY idx_qc_id (tenant_id,`qc_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/qc/indicator/MesQcIndicatorDO.java
CREATE TABLE IF NOT EXISTS `mes_qc_indicator` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `code` VARCHAR(255) NULL,
  `name` VARCHAR(255) NULL,
  `type` INT NULL,
  `tool` LONGTEXT NULL,
  `result_type` INT NULL,
  `result_specification` LONGTEXT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/qc/indicatorresult/MesQcIndicatorResultDetailDO.java
CREATE TABLE IF NOT EXISTS `mes_qc_indicator_result_detail` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `result_id` BIGINT NULL,
  `indicator_id` BIGINT NULL,
  `value` LONGTEXT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_indicator_id (tenant_id,`indicator_id`,deleted),
  KEY idx_result_id (tenant_id,`result_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/qc/indicatorresult/MesQcIndicatorResultDO.java
CREATE TABLE IF NOT EXISTS `mes_qc_indicator_result` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `code` VARCHAR(255) NULL,
  `qc_id` BIGINT NULL,
  `qc_type` INT NULL,
  `item_id` BIGINT NULL,
  `sn` LONGTEXT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_item_id (tenant_id,`item_id`,deleted),
  KEY idx_qc_id (tenant_id,`qc_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/qc/ipqc/MesQcIpqcDO.java
CREATE TABLE IF NOT EXISTS `mes_qc_ipqc` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `code` VARCHAR(255) NULL,
  `name` VARCHAR(255) NULL,
  `type` INT NULL,
  `template_id` BIGINT NULL,
  `source_doc_type` INT NULL,
  `source_doc_id` BIGINT NULL,
  `source_line_id` BIGINT NULL,
  `source_doc_code` VARCHAR(255) NULL,
  `work_order_id` BIGINT NULL,
  `task_id` BIGINT NULL,
  `workstation_id` BIGINT NULL,
  `process_id` BIGINT NULL,
  `item_id` BIGINT NULL,
  `check_quantity` DECIMAL(24,6) NULL,
  `qualified_quantity` DECIMAL(24,6) NULL,
  `unqualified_quantity` DECIMAL(24,6) NULL,
  `labor_scrap_quantity` DECIMAL(24,6) NULL,
  `material_scrap_quantity` DECIMAL(24,6) NULL,
  `other_scrap_quantity` DECIMAL(24,6) NULL,
  `critical_rate` DECIMAL(24,6) NULL,
  `major_rate` DECIMAL(24,6) NULL,
  `minor_rate` DECIMAL(24,6) NULL,
  `critical_quantity` INT NULL,
  `major_quantity` INT NULL,
  `minor_quantity` INT NULL,
  `check_result` INT NULL,
  `inspect_date` DATETIME(3) NULL,
  `inspector_user_id` BIGINT NULL,
  `status` INT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_inspector_user_id (tenant_id,`inspector_user_id`,deleted),
  KEY idx_item_id (tenant_id,`item_id`,deleted),
  KEY idx_process_id (tenant_id,`process_id`,deleted),
  KEY idx_source_doc_id (tenant_id,`source_doc_id`,deleted),
  KEY idx_source_line_id (tenant_id,`source_line_id`,deleted),
  KEY idx_task_id (tenant_id,`task_id`,deleted),
  KEY idx_template_id (tenant_id,`template_id`,deleted),
  KEY idx_work_order_id (tenant_id,`work_order_id`,deleted),
  KEY idx_workstation_id (tenant_id,`workstation_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/qc/ipqc/MesQcIpqcLineDO.java
CREATE TABLE IF NOT EXISTS `mes_qc_ipqc_line` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `ipqc_id` BIGINT NULL,
  `indicator_id` BIGINT NULL,
  `tool` LONGTEXT NULL,
  `check_method` LONGTEXT NULL,
  `standard_value` DECIMAL(24,6) NULL,
  `unit_measure_id` BIGINT NULL,
  `max_threshold` DECIMAL(24,6) NULL,
  `min_threshold` DECIMAL(24,6) NULL,
  `critical_quantity` INT NULL,
  `major_quantity` INT NULL,
  `minor_quantity` INT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_indicator_id (tenant_id,`indicator_id`,deleted),
  KEY idx_ipqc_id (tenant_id,`ipqc_id`,deleted),
  KEY idx_unit_measure_id (tenant_id,`unit_measure_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/qc/iqc/MesQcIqcDO.java
CREATE TABLE IF NOT EXISTS `mes_qc_iqc` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `code` VARCHAR(255) NULL,
  `name` VARCHAR(255) NULL,
  `template_id` BIGINT NULL,
  `source_doc_type` INT NULL,
  `source_doc_id` BIGINT NULL,
  `source_line_id` BIGINT NULL,
  `source_doc_code` VARCHAR(255) NULL,
  `vendor_id` BIGINT NULL,
  `vendor_batch` LONGTEXT NULL,
  `item_id` BIGINT NULL,
  `received_quantity` DECIMAL(24,6) NULL,
  `check_quantity` DECIMAL(24,6) NULL,
  `qualified_quantity` DECIMAL(24,6) NULL,
  `unqualified_quantity` DECIMAL(24,6) NULL,
  `critical_rate` DECIMAL(24,6) NULL,
  `major_rate` DECIMAL(24,6) NULL,
  `minor_rate` DECIMAL(24,6) NULL,
  `critical_quantity` INT NULL,
  `major_quantity` INT NULL,
  `minor_quantity` INT NULL,
  `check_result` INT NULL,
  `receive_date` DATETIME(3) NULL,
  `inspect_date` DATETIME(3) NULL,
  `inspector_user_id` BIGINT NULL,
  `status` INT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_inspector_user_id (tenant_id,`inspector_user_id`,deleted),
  KEY idx_item_id (tenant_id,`item_id`,deleted),
  KEY idx_source_doc_id (tenant_id,`source_doc_id`,deleted),
  KEY idx_source_line_id (tenant_id,`source_line_id`,deleted),
  KEY idx_template_id (tenant_id,`template_id`,deleted),
  KEY idx_vendor_id (tenant_id,`vendor_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/qc/iqc/MesQcIqcLineDO.java
CREATE TABLE IF NOT EXISTS `mes_qc_iqc_line` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `iqc_id` BIGINT NULL,
  `indicator_id` BIGINT NULL,
  `tool` LONGTEXT NULL,
  `check_method` LONGTEXT NULL,
  `standard_value` DECIMAL(24,6) NULL,
  `unit_measure_id` BIGINT NULL,
  `max_threshold` DECIMAL(24,6) NULL,
  `min_threshold` DECIMAL(24,6) NULL,
  `critical_quantity` INT NULL,
  `major_quantity` INT NULL,
  `minor_quantity` INT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_indicator_id (tenant_id,`indicator_id`,deleted),
  KEY idx_iqc_id (tenant_id,`iqc_id`,deleted),
  KEY idx_unit_measure_id (tenant_id,`unit_measure_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/qc/oqc/MesQcOqcDO.java
CREATE TABLE IF NOT EXISTS `mes_qc_oqc` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `code` VARCHAR(255) NULL,
  `name` VARCHAR(255) NULL,
  `template_id` BIGINT NULL,
  `source_doc_type` INT NULL,
  `source_doc_id` BIGINT NULL,
  `source_line_id` BIGINT NULL,
  `source_doc_code` VARCHAR(255) NULL,
  `client_id` BIGINT NULL,
  `batch_code` VARCHAR(255) NULL,
  `item_id` BIGINT NULL,
  `min_check_quantity` INT NULL,
  `max_unqualified_quantity` INT NULL,
  `out_quantity` DECIMAL(24,6) NULL,
  `check_quantity` DECIMAL(24,6) NULL,
  `qualified_quantity` DECIMAL(24,6) NULL,
  `unqualified_quantity` DECIMAL(24,6) NULL,
  `critical_rate` DECIMAL(24,6) NULL,
  `major_rate` DECIMAL(24,6) NULL,
  `minor_rate` DECIMAL(24,6) NULL,
  `critical_quantity` INT NULL,
  `major_quantity` INT NULL,
  `minor_quantity` INT NULL,
  `check_result` INT NULL,
  `out_date` DATETIME(3) NULL,
  `inspect_date` DATETIME(3) NULL,
  `inspector_user_id` BIGINT NULL,
  `status` INT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_client_id (tenant_id,`client_id`,deleted),
  KEY idx_inspector_user_id (tenant_id,`inspector_user_id`,deleted),
  KEY idx_item_id (tenant_id,`item_id`,deleted),
  KEY idx_source_doc_id (tenant_id,`source_doc_id`,deleted),
  KEY idx_source_line_id (tenant_id,`source_line_id`,deleted),
  KEY idx_template_id (tenant_id,`template_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/qc/oqc/MesQcOqcLineDO.java
CREATE TABLE IF NOT EXISTS `mes_qc_oqc_line` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `oqc_id` BIGINT NULL,
  `indicator_id` BIGINT NULL,
  `tool` LONGTEXT NULL,
  `check_method` LONGTEXT NULL,
  `standard_value` DECIMAL(24,6) NULL,
  `unit_measure_id` BIGINT NULL,
  `max_threshold` DECIMAL(24,6) NULL,
  `min_threshold` DECIMAL(24,6) NULL,
  `critical_quantity` INT NULL,
  `major_quantity` INT NULL,
  `minor_quantity` INT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_indicator_id (tenant_id,`indicator_id`,deleted),
  KEY idx_oqc_id (tenant_id,`oqc_id`,deleted),
  KEY idx_unit_measure_id (tenant_id,`unit_measure_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/qc/rqc/MesQcRqcDO.java
CREATE TABLE IF NOT EXISTS `mes_qc_rqc` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `code` VARCHAR(255) NULL,
  `name` VARCHAR(255) NULL,
  `template_id` BIGINT NULL,
  `source_doc_type` INT NULL,
  `source_doc_id` BIGINT NULL,
  `source_line_id` BIGINT NULL,
  `source_doc_code` VARCHAR(255) NULL,
  `type` INT NULL,
  `item_id` BIGINT NULL,
  `batch_code` VARCHAR(255) NULL,
  `check_quantity` DECIMAL(24,6) NULL,
  `qualified_quantity` DECIMAL(24,6) NULL,
  `unqualified_quantity` DECIMAL(24,6) NULL,
  `critical_rate` DECIMAL(24,6) NULL,
  `major_rate` DECIMAL(24,6) NULL,
  `minor_rate` DECIMAL(24,6) NULL,
  `critical_quantity` INT NULL,
  `major_quantity` INT NULL,
  `minor_quantity` INT NULL,
  `check_result` INT NULL,
  `inspect_date` DATETIME(3) NULL,
  `inspector_user_id` BIGINT NULL,
  `status` INT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_inspector_user_id (tenant_id,`inspector_user_id`,deleted),
  KEY idx_item_id (tenant_id,`item_id`,deleted),
  KEY idx_source_doc_id (tenant_id,`source_doc_id`,deleted),
  KEY idx_source_line_id (tenant_id,`source_line_id`,deleted),
  KEY idx_template_id (tenant_id,`template_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/qc/rqc/MesQcRqcLineDO.java
CREATE TABLE IF NOT EXISTS `mes_qc_rqc_line` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `rqc_id` BIGINT NULL,
  `indicator_id` BIGINT NULL,
  `tool` LONGTEXT NULL,
  `check_method` LONGTEXT NULL,
  `standard_value` DECIMAL(24,6) NULL,
  `unit_measure_id` BIGINT NULL,
  `max_threshold` DECIMAL(24,6) NULL,
  `min_threshold` DECIMAL(24,6) NULL,
  `critical_quantity` INT NULL,
  `major_quantity` INT NULL,
  `minor_quantity` INT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_indicator_id (tenant_id,`indicator_id`,deleted),
  KEY idx_rqc_id (tenant_id,`rqc_id`,deleted),
  KEY idx_unit_measure_id (tenant_id,`unit_measure_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/qc/template/MesQcTemplateDO.java
CREATE TABLE IF NOT EXISTS `mes_qc_template` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `code` VARCHAR(255) NULL,
  `name` VARCHAR(255) NULL,
  `types` LONGTEXT NULL,
  `status` INT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/qc/template/MesQcTemplateIndicatorDO.java
CREATE TABLE IF NOT EXISTS `mes_qc_template_indicator` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `template_id` BIGINT NULL,
  `indicator_id` BIGINT NULL,
  `check_method` LONGTEXT NULL,
  `standard_value` DECIMAL(24,6) NULL,
  `unit_measure_id` BIGINT NULL,
  `threshold_max` DECIMAL(24,6) NULL,
  `threshold_min` DECIMAL(24,6) NULL,
  `doc_url` LONGTEXT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_indicator_id (tenant_id,`indicator_id`,deleted),
  KEY idx_template_id (tenant_id,`template_id`,deleted),
  KEY idx_unit_measure_id (tenant_id,`unit_measure_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/qc/template/MesQcTemplateItemDO.java
CREATE TABLE IF NOT EXISTS `mes_qc_template_item` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `template_id` BIGINT NULL,
  `item_id` BIGINT NULL,
  `quantity_check` INT NULL,
  `quantity_unqualified` INT NULL,
  `critical_rate` DECIMAL(24,6) NULL,
  `major_rate` DECIMAL(24,6) NULL,
  `minor_rate` DECIMAL(24,6) NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_item_id (tenant_id,`item_id`,deleted),
  KEY idx_template_id (tenant_id,`template_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/tm/tool/MesTmToolDO.java
CREATE TABLE IF NOT EXISTS `mes_tm_tool` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `code` VARCHAR(255) NULL,
  `name` VARCHAR(255) NULL,
  `brand` LONGTEXT NULL,
  `specification` LONGTEXT NULL,
  `tool_type_id` BIGINT NULL,
  `quantity` INT NULL,
  `available_quantity` INT NULL,
  `mainten_type` INT NULL,
  `next_mainten_period` INT NULL,
  `next_mainten_date` DATETIME(3) NULL,
  `status` INT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_tool_type_id (tenant_id,`tool_type_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/tm/tool/MesTmToolTypeDO.java
CREATE TABLE IF NOT EXISTS `mes_tm_tool_type` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `code` VARCHAR(255) NULL,
  `name` VARCHAR(255) NULL,
  `code_flag` BIT(1) NOT NULL DEFAULT b'0',
  `mainten_type` INT NULL,
  `mainten_period` INT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/wm/arrivalnotice/MesWmArrivalNoticeDO.java
CREATE TABLE IF NOT EXISTS `mes_wm_arrival_notice` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `code` VARCHAR(255) NULL,
  `name` VARCHAR(255) NULL,
  `purchase_order_code` VARCHAR(255) NULL,
  `vendor_id` BIGINT NULL,
  `arrival_date` DATETIME(3) NULL,
  `contact_name` VARCHAR(255) NULL,
  `contact_telephone` LONGTEXT NULL,
  `status` INT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_vendor_id (tenant_id,`vendor_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/wm/arrivalnotice/MesWmArrivalNoticeLineDO.java
CREATE TABLE IF NOT EXISTS `mes_wm_arrival_notice_line` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `notice_id` BIGINT NULL,
  `item_id` BIGINT NULL,
  `arrival_quantity` DECIMAL(24,6) NULL,
  `qualified_quantity` DECIMAL(24,6) NULL,
  `iqc_check_flag` BIT(1) NOT NULL DEFAULT b'0',
  `iqc_id` BIGINT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_iqc_id (tenant_id,`iqc_id`,deleted),
  KEY idx_item_id (tenant_id,`item_id`,deleted),
  KEY idx_notice_id (tenant_id,`notice_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/wm/barcode/MesWmBarcodeConfigDO.java
CREATE TABLE IF NOT EXISTS `mes_wm_barcode_config` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `format` INT NULL,
  `biz_type` INT NULL,
  `content_format` LONGTEXT NULL,
  `content_example` LONGTEXT NULL,
  `auto_generate_flag` BIT(1) NOT NULL DEFAULT b'0',
  `default_template` LONGTEXT NULL,
  `status` INT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/wm/barcode/MesWmBarcodeDO.java
CREATE TABLE IF NOT EXISTS `mes_wm_barcode` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `config_id` BIGINT NULL,
  `format` INT NULL,
  `biz_type` INT NULL,
  `content` LONGTEXT NULL,
  `biz_id` BIGINT NULL,
  `biz_code` VARCHAR(255) NULL,
  `biz_name` VARCHAR(255) NULL,
  `status` INT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_biz_id (tenant_id,`biz_id`,deleted),
  KEY idx_config_id (tenant_id,`config_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/wm/batch/MesWmBatchDO.java
CREATE TABLE IF NOT EXISTS `mes_wm_batch` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `code` VARCHAR(255) NULL,
  `item_id` BIGINT NULL,
  `produce_date` DATETIME(3) NULL,
  `expire_date` DATETIME(3) NULL,
  `receipt_date` DATETIME(3) NULL,
  `vendor_id` BIGINT NULL,
  `client_id` BIGINT NULL,
  `sales_order_code` VARCHAR(255) NULL,
  `purchase_order_code` VARCHAR(255) NULL,
  `work_order_id` BIGINT NULL,
  `task_id` BIGINT NULL,
  `workstation_id` BIGINT NULL,
  `tool_id` BIGINT NULL,
  `mold_id` BIGINT NULL,
  `lot_number` LONGTEXT NULL,
  `quality_status` INT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_client_id (tenant_id,`client_id`,deleted),
  KEY idx_item_id (tenant_id,`item_id`,deleted),
  KEY idx_mold_id (tenant_id,`mold_id`,deleted),
  KEY idx_task_id (tenant_id,`task_id`,deleted),
  KEY idx_tool_id (tenant_id,`tool_id`,deleted),
  KEY idx_vendor_id (tenant_id,`vendor_id`,deleted),
  KEY idx_work_order_id (tenant_id,`work_order_id`,deleted),
  KEY idx_workstation_id (tenant_id,`workstation_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/wm/itemconsume/MesWmItemConsumeDetailDO.java
CREATE TABLE IF NOT EXISTS `mes_wm_item_consume_detail` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `consume_id` BIGINT NULL,
  `line_id` BIGINT NULL,
  `material_stock_id` BIGINT NULL,
  `item_id` BIGINT NULL,
  `quantity` DECIMAL(24,6) NULL,
  `batch_id` BIGINT NULL,
  `batch_code` VARCHAR(255) NULL,
  `warehouse_id` BIGINT NULL,
  `location_id` BIGINT NULL,
  `area_id` BIGINT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_area_id (tenant_id,`area_id`,deleted),
  KEY idx_batch_id (tenant_id,`batch_id`,deleted),
  KEY idx_consume_id (tenant_id,`consume_id`,deleted),
  KEY idx_item_id (tenant_id,`item_id`,deleted),
  KEY idx_line_id (tenant_id,`line_id`,deleted),
  KEY idx_location_id (tenant_id,`location_id`,deleted),
  KEY idx_material_stock_id (tenant_id,`material_stock_id`,deleted),
  KEY idx_warehouse_id (tenant_id,`warehouse_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/wm/itemconsume/MesWmItemConsumeDO.java
CREATE TABLE IF NOT EXISTS `mes_wm_item_consume` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `work_order_id` BIGINT NULL,
  `task_id` BIGINT NULL,
  `workstation_id` BIGINT NULL,
  `process_id` BIGINT NULL,
  `feedback_id` BIGINT NULL,
  `consume_date` DATETIME(3) NULL,
  `status` INT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_feedback_id (tenant_id,`feedback_id`,deleted),
  KEY idx_process_id (tenant_id,`process_id`,deleted),
  KEY idx_task_id (tenant_id,`task_id`,deleted),
  KEY idx_work_order_id (tenant_id,`work_order_id`,deleted),
  KEY idx_workstation_id (tenant_id,`workstation_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/wm/itemconsume/MesWmItemConsumeLineDO.java
CREATE TABLE IF NOT EXISTS `mes_wm_item_consume_line` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `consume_id` BIGINT NULL,
  `item_id` BIGINT NULL,
  `quantity` DECIMAL(24,6) NULL,
  `batch_id` BIGINT NULL,
  `batch_code` VARCHAR(255) NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_batch_id (tenant_id,`batch_id`,deleted),
  KEY idx_consume_id (tenant_id,`consume_id`,deleted),
  KEY idx_item_id (tenant_id,`item_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/wm/itemreceipt/MesWmItemReceiptDetailDO.java
CREATE TABLE IF NOT EXISTS `mes_wm_item_receipt_detail` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `line_id` BIGINT NULL,
  `receipt_id` BIGINT NULL,
  `item_id` BIGINT NULL,
  `quantity` DECIMAL(24,6) NULL,
  `batch_id` BIGINT NULL,
  `warehouse_id` BIGINT NULL,
  `location_id` BIGINT NULL,
  `area_id` BIGINT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_area_id (tenant_id,`area_id`,deleted),
  KEY idx_batch_id (tenant_id,`batch_id`,deleted),
  KEY idx_item_id (tenant_id,`item_id`,deleted),
  KEY idx_line_id (tenant_id,`line_id`,deleted),
  KEY idx_location_id (tenant_id,`location_id`,deleted),
  KEY idx_receipt_id (tenant_id,`receipt_id`,deleted),
  KEY idx_warehouse_id (tenant_id,`warehouse_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/wm/itemreceipt/MesWmItemReceiptDO.java
CREATE TABLE IF NOT EXISTS `mes_wm_item_receipt` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `code` VARCHAR(255) NULL,
  `name` VARCHAR(255) NULL,
  `iqc_id` BIGINT NULL,
  `notice_id` BIGINT NULL,
  `purchase_order_code` VARCHAR(255) NULL,
  `vendor_id` BIGINT NULL,
  `receipt_date` DATETIME(3) NULL,
  `status` INT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_iqc_id (tenant_id,`iqc_id`,deleted),
  KEY idx_notice_id (tenant_id,`notice_id`,deleted),
  KEY idx_vendor_id (tenant_id,`vendor_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/wm/itemreceipt/MesWmItemReceiptLineDO.java
CREATE TABLE IF NOT EXISTS `mes_wm_item_receipt_line` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `receipt_id` BIGINT NULL,
  `arrival_notice_line_id` BIGINT NULL,
  `item_id` BIGINT NULL,
  `received_quantity` DECIMAL(24,6) NULL,
  `batch_id` BIGINT NULL,
  `batch_code` VARCHAR(255) NULL,
  `production_date` DATETIME(3) NULL,
  `expire_date` DATETIME(3) NULL,
  `lot_number` LONGTEXT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_arrival_notice_line_id (tenant_id,`arrival_notice_line_id`,deleted),
  KEY idx_batch_id (tenant_id,`batch_id`,deleted),
  KEY idx_item_id (tenant_id,`item_id`,deleted),
  KEY idx_receipt_id (tenant_id,`receipt_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/wm/materialstock/MesWmMaterialStockDO.java
CREATE TABLE IF NOT EXISTS `mes_wm_material_stock` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `item_type_id` BIGINT NULL,
  `item_id` BIGINT NULL,
  `batch_id` BIGINT NULL,
  `batch_code` VARCHAR(255) NULL,
  `warehouse_id` BIGINT NULL,
  `location_id` BIGINT NULL,
  `area_id` BIGINT NULL,
  `vendor_id` BIGINT NULL,
  `quantity` DECIMAL(24,6) NULL,
  `receipt_time` DATETIME(3) NULL,
  `frozen` BIT(1) NOT NULL DEFAULT b'0',
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_area_id (tenant_id,`area_id`,deleted),
  KEY idx_batch_id (tenant_id,`batch_id`,deleted),
  KEY idx_item_id (tenant_id,`item_id`,deleted),
  KEY idx_item_type_id (tenant_id,`item_type_id`,deleted),
  KEY idx_location_id (tenant_id,`location_id`,deleted),
  KEY idx_vendor_id (tenant_id,`vendor_id`,deleted),
  KEY idx_warehouse_id (tenant_id,`warehouse_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/wm/miscissue/MesWmMiscIssueDetailDO.java
CREATE TABLE IF NOT EXISTS `mes_wm_misc_issue_detail` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `issue_id` BIGINT NULL,
  `line_id` BIGINT NULL,
  `material_stock_id` BIGINT NULL,
  `item_id` BIGINT NULL,
  `quantity` DECIMAL(24,6) NULL,
  `batch_id` BIGINT NULL,
  `batch_code` VARCHAR(255) NULL,
  `warehouse_id` BIGINT NULL,
  `location_id` BIGINT NULL,
  `area_id` BIGINT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_area_id (tenant_id,`area_id`,deleted),
  KEY idx_batch_id (tenant_id,`batch_id`,deleted),
  KEY idx_issue_id (tenant_id,`issue_id`,deleted),
  KEY idx_item_id (tenant_id,`item_id`,deleted),
  KEY idx_line_id (tenant_id,`line_id`,deleted),
  KEY idx_location_id (tenant_id,`location_id`,deleted),
  KEY idx_material_stock_id (tenant_id,`material_stock_id`,deleted),
  KEY idx_warehouse_id (tenant_id,`warehouse_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/wm/miscissue/MesWmMiscIssueDO.java
CREATE TABLE IF NOT EXISTS `mes_wm_misc_issue` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `code` VARCHAR(255) NULL,
  `name` VARCHAR(255) NULL,
  `type` INT NULL,
  `source_doc_type` LONGTEXT NULL,
  `source_doc_id` BIGINT NULL,
  `source_doc_code` VARCHAR(255) NULL,
  `issue_date` DATETIME(3) NULL,
  `status` INT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_source_doc_id (tenant_id,`source_doc_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/wm/miscissue/MesWmMiscIssueLineDO.java
CREATE TABLE IF NOT EXISTS `mes_wm_misc_issue_line` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `issue_id` BIGINT NULL,
  `source_doc_line_id` BIGINT NULL,
  `material_stock_id` BIGINT NULL,
  `item_id` BIGINT NULL,
  `quantity` DECIMAL(24,6) NULL,
  `batch_id` BIGINT NULL,
  `batch_code` VARCHAR(255) NULL,
  `warehouse_id` BIGINT NULL,
  `location_id` BIGINT NULL,
  `area_id` BIGINT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_area_id (tenant_id,`area_id`,deleted),
  KEY idx_batch_id (tenant_id,`batch_id`,deleted),
  KEY idx_issue_id (tenant_id,`issue_id`,deleted),
  KEY idx_item_id (tenant_id,`item_id`,deleted),
  KEY idx_location_id (tenant_id,`location_id`,deleted),
  KEY idx_material_stock_id (tenant_id,`material_stock_id`,deleted),
  KEY idx_source_doc_line_id (tenant_id,`source_doc_line_id`,deleted),
  KEY idx_warehouse_id (tenant_id,`warehouse_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/wm/miscreceipt/MesWmMiscReceiptDetailDO.java
CREATE TABLE IF NOT EXISTS `mes_wm_misc_receipt_detail` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `receipt_id` BIGINT NULL,
  `line_id` BIGINT NULL,
  `item_id` BIGINT NULL,
  `quantity` DECIMAL(24,6) NULL,
  `batch_code` VARCHAR(255) NULL,
  `warehouse_id` BIGINT NULL,
  `location_id` BIGINT NULL,
  `area_id` BIGINT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_area_id (tenant_id,`area_id`,deleted),
  KEY idx_item_id (tenant_id,`item_id`,deleted),
  KEY idx_line_id (tenant_id,`line_id`,deleted),
  KEY idx_location_id (tenant_id,`location_id`,deleted),
  KEY idx_receipt_id (tenant_id,`receipt_id`,deleted),
  KEY idx_warehouse_id (tenant_id,`warehouse_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/wm/miscreceipt/MesWmMiscReceiptDO.java
CREATE TABLE IF NOT EXISTS `mes_wm_misc_receipt` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `code` VARCHAR(255) NULL,
  `name` VARCHAR(255) NULL,
  `type` INT NULL,
  `source_doc_type` LONGTEXT NULL,
  `source_doc_id` BIGINT NULL,
  `source_doc_code` VARCHAR(255) NULL,
  `receipt_date` DATETIME(3) NULL,
  `status` INT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_source_doc_id (tenant_id,`source_doc_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/wm/miscreceipt/MesWmMiscReceiptLineDO.java
CREATE TABLE IF NOT EXISTS `mes_wm_misc_receipt_line` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `receipt_id` BIGINT NULL,
  `item_id` BIGINT NULL,
  `quantity` DECIMAL(24,6) NULL,
  `batch_code` VARCHAR(255) NULL,
  `warehouse_id` BIGINT NULL,
  `location_id` BIGINT NULL,
  `area_id` BIGINT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_area_id (tenant_id,`area_id`,deleted),
  KEY idx_item_id (tenant_id,`item_id`,deleted),
  KEY idx_location_id (tenant_id,`location_id`,deleted),
  KEY idx_receipt_id (tenant_id,`receipt_id`,deleted),
  KEY idx_warehouse_id (tenant_id,`warehouse_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/wm/outsourceissue/MesWmOutsourceIssueDetailDO.java
CREATE TABLE IF NOT EXISTS `mes_wm_outsource_issue_detail` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `line_id` BIGINT NULL,
  `issue_id` BIGINT NULL,
  `material_stock_id` BIGINT NULL,
  `item_id` BIGINT NULL,
  `quantity` DECIMAL(24,6) NULL,
  `batch_id` BIGINT NULL,
  `warehouse_id` BIGINT NULL,
  `location_id` BIGINT NULL,
  `area_id` BIGINT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_area_id (tenant_id,`area_id`,deleted),
  KEY idx_batch_id (tenant_id,`batch_id`,deleted),
  KEY idx_issue_id (tenant_id,`issue_id`,deleted),
  KEY idx_item_id (tenant_id,`item_id`,deleted),
  KEY idx_line_id (tenant_id,`line_id`,deleted),
  KEY idx_location_id (tenant_id,`location_id`,deleted),
  KEY idx_material_stock_id (tenant_id,`material_stock_id`,deleted),
  KEY idx_warehouse_id (tenant_id,`warehouse_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/wm/outsourceissue/MesWmOutsourceIssueDO.java
CREATE TABLE IF NOT EXISTS `mes_wm_outsource_issue` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `code` VARCHAR(255) NULL,
  `name` VARCHAR(255) NULL,
  `vendor_id` BIGINT NULL,
  `work_order_id` BIGINT NULL,
  `issue_date` DATETIME(3) NULL,
  `status` INT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_vendor_id (tenant_id,`vendor_id`,deleted),
  KEY idx_work_order_id (tenant_id,`work_order_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/wm/outsourceissue/MesWmOutsourceIssueLineDO.java
CREATE TABLE IF NOT EXISTS `mes_wm_outsource_issue_line` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `issue_id` BIGINT NULL,
  `material_stock_id` BIGINT NULL,
  `item_id` BIGINT NULL,
  `quantity` DECIMAL(24,6) NULL,
  `batch_id` BIGINT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_batch_id (tenant_id,`batch_id`,deleted),
  KEY idx_issue_id (tenant_id,`issue_id`,deleted),
  KEY idx_item_id (tenant_id,`item_id`,deleted),
  KEY idx_material_stock_id (tenant_id,`material_stock_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/wm/outsourcereceipt/MesWmOutsourceReceiptDetailDO.java
CREATE TABLE IF NOT EXISTS `mes_wm_outsource_receipt_detail` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `line_id` BIGINT NULL,
  `receipt_id` BIGINT NULL,
  `item_id` BIGINT NULL,
  `quantity` DECIMAL(24,6) NULL,
  `batch_id` BIGINT NULL,
  `warehouse_id` BIGINT NULL,
  `location_id` BIGINT NULL,
  `area_id` BIGINT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_area_id (tenant_id,`area_id`,deleted),
  KEY idx_batch_id (tenant_id,`batch_id`,deleted),
  KEY idx_item_id (tenant_id,`item_id`,deleted),
  KEY idx_line_id (tenant_id,`line_id`,deleted),
  KEY idx_location_id (tenant_id,`location_id`,deleted),
  KEY idx_receipt_id (tenant_id,`receipt_id`,deleted),
  KEY idx_warehouse_id (tenant_id,`warehouse_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/wm/outsourcereceipt/MesWmOutsourceReceiptDO.java
CREATE TABLE IF NOT EXISTS `mes_wm_outsource_receipt` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `code` VARCHAR(255) NULL,
  `name` VARCHAR(255) NULL,
  `work_order_id` BIGINT NULL,
  `vendor_id` BIGINT NULL,
  `receipt_date` DATETIME(3) NULL,
  `status` INT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_vendor_id (tenant_id,`vendor_id`,deleted),
  KEY idx_work_order_id (tenant_id,`work_order_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/wm/outsourcereceipt/MesWmOutsourceReceiptLineDO.java
CREATE TABLE IF NOT EXISTS `mes_wm_outsource_receipt_line` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `receipt_id` BIGINT NULL,
  `item_id` BIGINT NULL,
  `quantity` DECIMAL(24,6) NULL,
  `batch_id` BIGINT NULL,
  `batch_code` VARCHAR(255) NULL,
  `production_date` DATETIME(3) NULL,
  `expire_date` DATETIME(3) NULL,
  `lot_number` LONGTEXT NULL,
  `remark` LONGTEXT NULL,
  `iqc_id` BIGINT NULL,
  `iqc_check_flag` BIT(1) NOT NULL DEFAULT b'0',
  `quality_status` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_batch_id (tenant_id,`batch_id`,deleted),
  KEY idx_iqc_id (tenant_id,`iqc_id`,deleted),
  KEY idx_item_id (tenant_id,`item_id`,deleted),
  KEY idx_receipt_id (tenant_id,`receipt_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/wm/packages/MesWmPackageDO.java
CREATE TABLE IF NOT EXISTS `mes_wm_package` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `code` VARCHAR(255) NULL,
  `parent_id` BIGINT NULL,
  `package_date` DATETIME(3) NULL,
  `sales_order_code` VARCHAR(255) NULL,
  `invoice_code` VARCHAR(255) NULL,
  `client_id` BIGINT NULL,
  `length` DECIMAL(24,6) NULL,
  `width` DECIMAL(24,6) NULL,
  `height` DECIMAL(24,6) NULL,
  `size_unit_id` BIGINT NULL,
  `net_weight` DECIMAL(24,6) NULL,
  `gross_weight` DECIMAL(24,6) NULL,
  `weight_unit_id` BIGINT NULL,
  `inspector_user_id` BIGINT NULL,
  `status` INT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_client_id (tenant_id,`client_id`,deleted),
  KEY idx_inspector_user_id (tenant_id,`inspector_user_id`,deleted),
  KEY idx_parent_id (tenant_id,`parent_id`,deleted),
  KEY idx_size_unit_id (tenant_id,`size_unit_id`,deleted),
  KEY idx_weight_unit_id (tenant_id,`weight_unit_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/wm/packages/MesWmPackageLineDO.java
CREATE TABLE IF NOT EXISTS `mes_wm_package_line` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `package_id` BIGINT NULL,
  `material_stock_id` BIGINT NULL,
  `item_id` BIGINT NULL,
  `quantity` DECIMAL(24,6) NULL,
  `work_order_id` BIGINT NULL,
  `expire_date` DATETIME(3) NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_item_id (tenant_id,`item_id`,deleted),
  KEY idx_material_stock_id (tenant_id,`material_stock_id`,deleted),
  KEY idx_package_id (tenant_id,`package_id`,deleted),
  KEY idx_work_order_id (tenant_id,`work_order_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/wm/productissue/MesWmProductIssueDetailDO.java
CREATE TABLE IF NOT EXISTS `mes_wm_product_issue_detail` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `issue_id` BIGINT NULL,
  `line_id` BIGINT NULL,
  `material_stock_id` BIGINT NULL,
  `item_id` BIGINT NULL,
  `quantity` DECIMAL(24,6) NULL,
  `batch_id` BIGINT NULL,
  `batch_code` VARCHAR(255) NULL,
  `warehouse_id` BIGINT NULL,
  `location_id` BIGINT NULL,
  `area_id` BIGINT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_area_id (tenant_id,`area_id`,deleted),
  KEY idx_batch_id (tenant_id,`batch_id`,deleted),
  KEY idx_issue_id (tenant_id,`issue_id`,deleted),
  KEY idx_item_id (tenant_id,`item_id`,deleted),
  KEY idx_line_id (tenant_id,`line_id`,deleted),
  KEY idx_location_id (tenant_id,`location_id`,deleted),
  KEY idx_material_stock_id (tenant_id,`material_stock_id`,deleted),
  KEY idx_warehouse_id (tenant_id,`warehouse_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/wm/productissue/MesWmProductIssueDO.java
CREATE TABLE IF NOT EXISTS `mes_wm_product_issue` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `code` VARCHAR(255) NULL,
  `name` VARCHAR(255) NULL,
  `workstation_id` BIGINT NULL,
  `work_order_id` BIGINT NULL,
  `task_id` BIGINT NULL,
  `issue_date` DATETIME(3) NULL,
  `required_time` DATETIME(3) NULL,
  `status` INT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_task_id (tenant_id,`task_id`,deleted),
  KEY idx_work_order_id (tenant_id,`work_order_id`,deleted),
  KEY idx_workstation_id (tenant_id,`workstation_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/wm/productissue/MesWmProductIssueLineDO.java
CREATE TABLE IF NOT EXISTS `mes_wm_product_issue_line` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `issue_id` BIGINT NULL,
  `item_id` BIGINT NULL,
  `quantity` DECIMAL(24,6) NULL,
  `batch_id` BIGINT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_batch_id (tenant_id,`batch_id`,deleted),
  KEY idx_issue_id (tenant_id,`issue_id`,deleted),
  KEY idx_item_id (tenant_id,`item_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/wm/productproduce/MesWmProductProduceDetailDO.java
CREATE TABLE IF NOT EXISTS `mes_wm_product_produce_detail` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `produce_id` BIGINT NULL,
  `line_id` BIGINT NULL,
  `item_id` BIGINT NULL,
  `quantity` DECIMAL(24,6) NULL,
  `batch_id` BIGINT NULL,
  `batch_code` VARCHAR(255) NULL,
  `warehouse_id` BIGINT NULL,
  `location_id` BIGINT NULL,
  `area_id` BIGINT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_area_id (tenant_id,`area_id`,deleted),
  KEY idx_batch_id (tenant_id,`batch_id`,deleted),
  KEY idx_item_id (tenant_id,`item_id`,deleted),
  KEY idx_line_id (tenant_id,`line_id`,deleted),
  KEY idx_location_id (tenant_id,`location_id`,deleted),
  KEY idx_produce_id (tenant_id,`produce_id`,deleted),
  KEY idx_warehouse_id (tenant_id,`warehouse_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/wm/productproduce/MesWmProductProduceDO.java
CREATE TABLE IF NOT EXISTS `mes_wm_product_produce` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `work_order_id` BIGINT NULL,
  `feedback_id` BIGINT NULL,
  `task_id` BIGINT NULL,
  `workstation_id` BIGINT NULL,
  `process_id` BIGINT NULL,
  `produce_date` DATETIME(3) NULL,
  `status` INT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_feedback_id (tenant_id,`feedback_id`,deleted),
  KEY idx_process_id (tenant_id,`process_id`,deleted),
  KEY idx_task_id (tenant_id,`task_id`,deleted),
  KEY idx_work_order_id (tenant_id,`work_order_id`,deleted),
  KEY idx_workstation_id (tenant_id,`workstation_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/wm/productproduce/MesWmProductProduceLineDO.java
CREATE TABLE IF NOT EXISTS `mes_wm_product_produce_line` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `produce_id` BIGINT NULL,
  `feedback_id` BIGINT NULL,
  `item_id` BIGINT NULL,
  `quantity` DECIMAL(24,6) NULL,
  `batch_id` BIGINT NULL,
  `batch_code` VARCHAR(255) NULL,
  `expire_date` DATETIME(3) NULL,
  `lot_number` LONGTEXT NULL,
  `quality_status` INT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_batch_id (tenant_id,`batch_id`,deleted),
  KEY idx_feedback_id (tenant_id,`feedback_id`,deleted),
  KEY idx_item_id (tenant_id,`item_id`,deleted),
  KEY idx_produce_id (tenant_id,`produce_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/wm/productreceipt/MesWmProductReceiptDetailDO.java
CREATE TABLE IF NOT EXISTS `mes_wm_product_receipt_detail` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `line_id` BIGINT NULL,
  `receipt_id` BIGINT NULL,
  `item_id` BIGINT NULL,
  `quantity` DECIMAL(24,6) NULL,
  `batch_id` BIGINT NULL,
  `warehouse_id` BIGINT NULL,
  `location_id` BIGINT NULL,
  `area_id` BIGINT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_area_id (tenant_id,`area_id`,deleted),
  KEY idx_batch_id (tenant_id,`batch_id`,deleted),
  KEY idx_item_id (tenant_id,`item_id`,deleted),
  KEY idx_line_id (tenant_id,`line_id`,deleted),
  KEY idx_location_id (tenant_id,`location_id`,deleted),
  KEY idx_receipt_id (tenant_id,`receipt_id`,deleted),
  KEY idx_warehouse_id (tenant_id,`warehouse_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/wm/productreceipt/MesWmProductReceiptDO.java
CREATE TABLE IF NOT EXISTS `mes_wm_product_receipt` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `code` VARCHAR(255) NULL,
  `name` VARCHAR(255) NULL,
  `work_order_id` BIGINT NULL,
  `item_id` BIGINT NULL,
  `receipt_date` DATETIME(3) NULL,
  `status` INT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_item_id (tenant_id,`item_id`,deleted),
  KEY idx_work_order_id (tenant_id,`work_order_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/wm/productreceipt/MesWmProductReceiptLineDO.java
CREATE TABLE IF NOT EXISTS `mes_wm_product_receipt_line` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `receipt_id` BIGINT NULL,
  `item_id` BIGINT NULL,
  `material_stock_id` BIGINT NULL,
  `quantity` DECIMAL(24,6) NULL,
  `batch_id` BIGINT NULL,
  `batch_code` VARCHAR(255) NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_batch_id (tenant_id,`batch_id`,deleted),
  KEY idx_item_id (tenant_id,`item_id`,deleted),
  KEY idx_material_stock_id (tenant_id,`material_stock_id`,deleted),
  KEY idx_receipt_id (tenant_id,`receipt_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/wm/productsales/MesWmProductSalesDetailDO.java
CREATE TABLE IF NOT EXISTS `mes_wm_product_sales_detail` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `line_id` BIGINT NULL,
  `sales_id` BIGINT NULL,
  `item_id` BIGINT NULL,
  `quantity` DECIMAL(24,6) NULL,
  `material_stock_id` BIGINT NULL,
  `batch_id` BIGINT NULL,
  `batch_code` VARCHAR(255) NULL,
  `warehouse_id` BIGINT NULL,
  `location_id` BIGINT NULL,
  `area_id` BIGINT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_area_id (tenant_id,`area_id`,deleted),
  KEY idx_batch_id (tenant_id,`batch_id`,deleted),
  KEY idx_item_id (tenant_id,`item_id`,deleted),
  KEY idx_line_id (tenant_id,`line_id`,deleted),
  KEY idx_location_id (tenant_id,`location_id`,deleted),
  KEY idx_material_stock_id (tenant_id,`material_stock_id`,deleted),
  KEY idx_sales_id (tenant_id,`sales_id`,deleted),
  KEY idx_warehouse_id (tenant_id,`warehouse_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/wm/productsales/MesWmProductSalesDO.java
CREATE TABLE IF NOT EXISTS `mes_wm_product_sales` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `code` VARCHAR(255) NULL,
  `name` VARCHAR(255) NULL,
  `client_id` BIGINT NULL,
  `sales_order_code` VARCHAR(255) NULL,
  `notice_id` BIGINT NULL,
  `sales_date` DATETIME(3) NULL,
  `contact_name` VARCHAR(255) NULL,
  `contact_telephone` LONGTEXT NULL,
  `contact_address` LONGTEXT NULL,
  `carrier` LONGTEXT NULL,
  `shipping_number` LONGTEXT NULL,
  `status` INT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_client_id (tenant_id,`client_id`,deleted),
  KEY idx_notice_id (tenant_id,`notice_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/wm/productsales/MesWmProductSalesLineDO.java
CREATE TABLE IF NOT EXISTS `mes_wm_product_sales_line` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `sales_id` BIGINT NULL,
  `notice_line_id` BIGINT NULL,
  `item_id` BIGINT NULL,
  `quantity` DECIMAL(24,6) NULL,
  `batch_id` BIGINT NULL,
  `batch_code` VARCHAR(255) NULL,
  `material_stock_id` BIGINT NULL,
  `oqc_check_flag` BIT(1) NOT NULL DEFAULT b'0',
  `oqc_id` BIGINT NULL,
  `quality_status` INT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_batch_id (tenant_id,`batch_id`,deleted),
  KEY idx_item_id (tenant_id,`item_id`,deleted),
  KEY idx_material_stock_id (tenant_id,`material_stock_id`,deleted),
  KEY idx_notice_line_id (tenant_id,`notice_line_id`,deleted),
  KEY idx_oqc_id (tenant_id,`oqc_id`,deleted),
  KEY idx_sales_id (tenant_id,`sales_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/wm/returnissue/MesWmReturnIssueDetailDO.java
CREATE TABLE IF NOT EXISTS `mes_wm_return_issue_detail` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `issue_id` BIGINT NULL,
  `line_id` BIGINT NULL,
  `material_stock_id` BIGINT NULL,
  `item_id` BIGINT NULL,
  `quantity` DECIMAL(24,6) NULL,
  `batch_id` BIGINT NULL,
  `batch_code` VARCHAR(255) NULL,
  `warehouse_id` BIGINT NULL,
  `location_id` BIGINT NULL,
  `area_id` BIGINT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_area_id (tenant_id,`area_id`,deleted),
  KEY idx_batch_id (tenant_id,`batch_id`,deleted),
  KEY idx_issue_id (tenant_id,`issue_id`,deleted),
  KEY idx_item_id (tenant_id,`item_id`,deleted),
  KEY idx_line_id (tenant_id,`line_id`,deleted),
  KEY idx_location_id (tenant_id,`location_id`,deleted),
  KEY idx_material_stock_id (tenant_id,`material_stock_id`,deleted),
  KEY idx_warehouse_id (tenant_id,`warehouse_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/wm/returnissue/MesWmReturnIssueDO.java
CREATE TABLE IF NOT EXISTS `mes_wm_return_issue` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `code` VARCHAR(255) NULL,
  `name` VARCHAR(255) NULL,
  `work_order_id` BIGINT NULL,
  `workstation_id` BIGINT NULL,
  `type` INT NULL,
  `return_date` DATETIME(3) NULL,
  `status` INT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_work_order_id (tenant_id,`work_order_id`,deleted),
  KEY idx_workstation_id (tenant_id,`workstation_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/wm/returnissue/MesWmReturnIssueLineDO.java
CREATE TABLE IF NOT EXISTS `mes_wm_return_issue_line` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `issue_id` BIGINT NULL,
  `material_stock_id` BIGINT NULL,
  `item_id` BIGINT NULL,
  `quantity` DECIMAL(24,6) NULL,
  `batch_id` BIGINT NULL,
  `batch_code` VARCHAR(255) NULL,
  `rqc_id` BIGINT NULL,
  `rqc_check_flag` BIT(1) NOT NULL DEFAULT b'0',
  `quality_status` INT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_batch_id (tenant_id,`batch_id`,deleted),
  KEY idx_issue_id (tenant_id,`issue_id`,deleted),
  KEY idx_item_id (tenant_id,`item_id`,deleted),
  KEY idx_material_stock_id (tenant_id,`material_stock_id`,deleted),
  KEY idx_rqc_id (tenant_id,`rqc_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/wm/returnsales/MesWmReturnSalesDetailDO.java
CREATE TABLE IF NOT EXISTS `mes_wm_return_sales_detail` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `return_id` BIGINT NULL,
  `line_id` BIGINT NULL,
  `item_id` BIGINT NULL,
  `quantity` DECIMAL(24,6) NULL,
  `batch_id` BIGINT NULL,
  `batch_code` VARCHAR(255) NULL,
  `warehouse_id` BIGINT NULL,
  `location_id` BIGINT NULL,
  `area_id` BIGINT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_area_id (tenant_id,`area_id`,deleted),
  KEY idx_batch_id (tenant_id,`batch_id`,deleted),
  KEY idx_item_id (tenant_id,`item_id`,deleted),
  KEY idx_line_id (tenant_id,`line_id`,deleted),
  KEY idx_location_id (tenant_id,`location_id`,deleted),
  KEY idx_return_id (tenant_id,`return_id`,deleted),
  KEY idx_warehouse_id (tenant_id,`warehouse_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/wm/returnsales/MesWmReturnSalesDO.java
CREATE TABLE IF NOT EXISTS `mes_wm_return_sales` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `code` VARCHAR(255) NULL,
  `name` VARCHAR(255) NULL,
  `sales_order_code` VARCHAR(255) NULL,
  `client_id` BIGINT NULL,
  `return_date` DATETIME(3) NULL,
  `return_reason` LONGTEXT NULL,
  `status` INT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_client_id (tenant_id,`client_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/wm/returnsales/MesWmReturnSalesLineDO.java
CREATE TABLE IF NOT EXISTS `mes_wm_return_sales_line` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `return_id` BIGINT NULL,
  `item_id` BIGINT NULL,
  `quantity` DECIMAL(24,6) NULL,
  `batch_id` BIGINT NULL,
  `batch_code` VARCHAR(255) NULL,
  `rqc_id` BIGINT NULL,
  `rqc_check_flag` BIT(1) NOT NULL DEFAULT b'0',
  `quality_status` INT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_batch_id (tenant_id,`batch_id`,deleted),
  KEY idx_item_id (tenant_id,`item_id`,deleted),
  KEY idx_return_id (tenant_id,`return_id`,deleted),
  KEY idx_rqc_id (tenant_id,`rqc_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/wm/returnvendor/MesWmReturnVendorDetailDO.java
CREATE TABLE IF NOT EXISTS `mes_wm_return_vendor_detail` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `return_id` BIGINT NULL,
  `line_id` BIGINT NULL,
  `material_stock_id` BIGINT NULL,
  `item_id` BIGINT NULL,
  `quantity` DECIMAL(24,6) NULL,
  `batch_id` BIGINT NULL,
  `batch_code` VARCHAR(255) NULL,
  `warehouse_id` BIGINT NULL,
  `location_id` BIGINT NULL,
  `area_id` BIGINT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_area_id (tenant_id,`area_id`,deleted),
  KEY idx_batch_id (tenant_id,`batch_id`,deleted),
  KEY idx_item_id (tenant_id,`item_id`,deleted),
  KEY idx_line_id (tenant_id,`line_id`,deleted),
  KEY idx_location_id (tenant_id,`location_id`,deleted),
  KEY idx_material_stock_id (tenant_id,`material_stock_id`,deleted),
  KEY idx_return_id (tenant_id,`return_id`,deleted),
  KEY idx_warehouse_id (tenant_id,`warehouse_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/wm/returnvendor/MesWmReturnVendorDO.java
CREATE TABLE IF NOT EXISTS `mes_wm_return_vendor` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `code` VARCHAR(255) NULL,
  `name` VARCHAR(255) NULL,
  `purchase_order_code` VARCHAR(255) NULL,
  `vendor_id` BIGINT NULL,
  `return_date` DATETIME(3) NULL,
  `return_reason` LONGTEXT NULL,
  `transport_code` VARCHAR(255) NULL,
  `transport_telephone` LONGTEXT NULL,
  `status` INT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_vendor_id (tenant_id,`vendor_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/wm/returnvendor/MesWmReturnVendorLineDO.java
CREATE TABLE IF NOT EXISTS `mes_wm_return_vendor_line` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `return_id` BIGINT NULL,
  `item_id` BIGINT NULL,
  `quantity` DECIMAL(24,6) NULL,
  `batch_id` BIGINT NULL,
  `batch_code` VARCHAR(255) NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_batch_id (tenant_id,`batch_id`,deleted),
  KEY idx_item_id (tenant_id,`item_id`,deleted),
  KEY idx_return_id (tenant_id,`return_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/wm/salesnotice/MesWmSalesNoticeDO.java
CREATE TABLE IF NOT EXISTS `mes_wm_sales_notice` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `code` VARCHAR(255) NULL,
  `name` VARCHAR(255) NULL,
  `sales_order_code` VARCHAR(255) NULL,
  `client_id` BIGINT NULL,
  `sales_date` DATETIME(3) NULL,
  `recipient_name` VARCHAR(255) NULL,
  `recipient_telephone` LONGTEXT NULL,
  `recipient_address` LONGTEXT NULL,
  `status` INT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_client_id (tenant_id,`client_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/wm/salesnotice/MesWmSalesNoticeLineDO.java
CREATE TABLE IF NOT EXISTS `mes_wm_sales_notice_line` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `notice_id` BIGINT NULL,
  `item_id` BIGINT NULL,
  `batch_id` BIGINT NULL,
  `batch_code` VARCHAR(255) NULL,
  `quantity` DECIMAL(24,6) NULL,
  `oqc_check_flag` BIT(1) NOT NULL DEFAULT b'0',
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_batch_id (tenant_id,`batch_id`,deleted),
  KEY idx_item_id (tenant_id,`item_id`,deleted),
  KEY idx_notice_id (tenant_id,`notice_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/wm/sn/MesWmSnDO.java
CREATE TABLE IF NOT EXISTS `mes_wm_sn` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `uuid` LONGTEXT NULL,
  `code` VARCHAR(255) NULL,
  `item_id` BIGINT NULL,
  `batch_code` VARCHAR(255) NULL,
  `work_order_id` BIGINT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_item_id (tenant_id,`item_id`,deleted),
  KEY idx_work_order_id (tenant_id,`work_order_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/wm/stocktaking/plan/MesWmStockTakingPlanDO.java
CREATE TABLE IF NOT EXISTS `mes_wm_stock_taking_plan` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `code` VARCHAR(255) NULL,
  `name` VARCHAR(255) NULL,
  `type` INT NULL,
  `start_time` DATETIME(3) NULL,
  `end_time` DATETIME(3) NULL,
  `blind_flag` BIT(1) NOT NULL DEFAULT b'0',
  `frozen` BIT(1) NOT NULL DEFAULT b'0',
  `status` INT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/wm/stocktaking/plan/MesWmStockTakingPlanParamDO.java
CREATE TABLE IF NOT EXISTS `mes_wm_stock_taking_plan_param` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `plan_id` BIGINT NULL,
  `type` INT NULL,
  `value_id` BIGINT NULL,
  `value_code` VARCHAR(255) NULL,
  `value_name` VARCHAR(255) NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_plan_id (tenant_id,`plan_id`,deleted),
  KEY idx_value_id (tenant_id,`value_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/wm/stocktaking/task/MesWmStockTakingTaskDO.java
CREATE TABLE IF NOT EXISTS `mes_wm_stock_taking_task` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `code` VARCHAR(255) NULL,
  `name` VARCHAR(255) NULL,
  `taking_date` DATETIME(3) NULL,
  `type` INT NULL,
  `user_id` BIGINT NULL,
  `plan_id` BIGINT NULL,
  `blind_flag` BIT(1) NOT NULL DEFAULT b'0',
  `frozen` BIT(1) NOT NULL DEFAULT b'0',
  `start_time` DATETIME(3) NULL,
  `end_time` DATETIME(3) NULL,
  `status` INT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_plan_id (tenant_id,`plan_id`,deleted),
  KEY idx_user_id (tenant_id,`user_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/wm/stocktaking/task/MesWmStockTakingTaskLineDO.java
CREATE TABLE IF NOT EXISTS `mes_wm_stock_taking_task_line` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `task_id` BIGINT NULL,
  `material_stock_id` BIGINT NULL,
  `item_id` BIGINT NULL,
  `batch_id` BIGINT NULL,
  `batch_code` VARCHAR(255) NULL,
  `quantity` DECIMAL(24,6) NULL,
  `taking_quantity` DECIMAL(24,6) NULL,
  `warehouse_id` BIGINT NULL,
  `location_id` BIGINT NULL,
  `area_id` BIGINT NULL,
  `status` INT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_area_id (tenant_id,`area_id`,deleted),
  KEY idx_batch_id (tenant_id,`batch_id`,deleted),
  KEY idx_item_id (tenant_id,`item_id`,deleted),
  KEY idx_location_id (tenant_id,`location_id`,deleted),
  KEY idx_material_stock_id (tenant_id,`material_stock_id`,deleted),
  KEY idx_task_id (tenant_id,`task_id`,deleted),
  KEY idx_warehouse_id (tenant_id,`warehouse_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/wm/stocktaking/task/MesWmStockTakingTaskResultDO.java
CREATE TABLE IF NOT EXISTS `mes_wm_stock_taking_task_result` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `task_id` BIGINT NULL,
  `line_id` BIGINT NULL,
  `material_stock_id` BIGINT NULL,
  `item_id` BIGINT NULL,
  `batch_id` BIGINT NULL,
  `batch_code` VARCHAR(255) NULL,
  `warehouse_id` BIGINT NULL,
  `location_id` BIGINT NULL,
  `area_id` BIGINT NULL,
  `quantity` DECIMAL(24,6) NULL,
  `taking_quantity` DECIMAL(24,6) NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_area_id (tenant_id,`area_id`,deleted),
  KEY idx_batch_id (tenant_id,`batch_id`,deleted),
  KEY idx_item_id (tenant_id,`item_id`,deleted),
  KEY idx_line_id (tenant_id,`line_id`,deleted),
  KEY idx_location_id (tenant_id,`location_id`,deleted),
  KEY idx_material_stock_id (tenant_id,`material_stock_id`,deleted),
  KEY idx_task_id (tenant_id,`task_id`,deleted),
  KEY idx_warehouse_id (tenant_id,`warehouse_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/wm/transaction/MesWmTransactionDO.java
CREATE TABLE IF NOT EXISTS `mes_wm_transaction` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `type` INT NULL,
  `biz_type` INT NULL,
  `biz_id` BIGINT NULL,
  `biz_code` VARCHAR(255) NULL,
  `biz_line_id` BIGINT NULL,
  `material_stock_id` BIGINT NULL,
  `related_transaction_id` BIGINT NULL,
  `item_id` BIGINT NULL,
  `quantity` DECIMAL(24,6) NULL,
  `batch_id` BIGINT NULL,
  `batch_code` VARCHAR(255) NULL,
  `warehouse_id` BIGINT NULL,
  `location_id` BIGINT NULL,
  `area_id` BIGINT NULL,
  `transaction_time` DATETIME(3) NULL,
  `erp_time` DATETIME(3) NULL,
  `receipt_time` DATETIME(3) NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_area_id (tenant_id,`area_id`,deleted),
  KEY idx_batch_id (tenant_id,`batch_id`,deleted),
  KEY idx_biz_id (tenant_id,`biz_id`,deleted),
  KEY idx_biz_line_id (tenant_id,`biz_line_id`,deleted),
  KEY idx_item_id (tenant_id,`item_id`,deleted),
  KEY idx_location_id (tenant_id,`location_id`,deleted),
  KEY idx_material_stock_id (tenant_id,`material_stock_id`,deleted),
  KEY idx_related_transaction_id (tenant_id,`related_transaction_id`,deleted),
  KEY idx_warehouse_id (tenant_id,`warehouse_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/wm/transfer/MesWmTransferDetailDO.java
CREATE TABLE IF NOT EXISTS `mes_wm_transfer_detail` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `line_id` BIGINT NULL,
  `transfer_id` BIGINT NULL,
  `item_id` BIGINT NULL,
  `quantity` DECIMAL(24,6) NULL,
  `batch_id` BIGINT NULL,
  `to_warehouse_id` BIGINT NULL,
  `to_location_id` BIGINT NULL,
  `to_area_id` BIGINT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_batch_id (tenant_id,`batch_id`,deleted),
  KEY idx_item_id (tenant_id,`item_id`,deleted),
  KEY idx_line_id (tenant_id,`line_id`,deleted),
  KEY idx_to_area_id (tenant_id,`to_area_id`,deleted),
  KEY idx_to_location_id (tenant_id,`to_location_id`,deleted),
  KEY idx_to_warehouse_id (tenant_id,`to_warehouse_id`,deleted),
  KEY idx_transfer_id (tenant_id,`transfer_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/wm/transfer/MesWmTransferDO.java
CREATE TABLE IF NOT EXISTS `mes_wm_transfer` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `code` VARCHAR(255) NULL,
  `name` VARCHAR(255) NULL,
  `type` INT NULL,
  `delivery_flag` BIT(1) NOT NULL DEFAULT b'0',
  `recipient_name` VARCHAR(255) NULL,
  `recipient_telephone` LONGTEXT NULL,
  `destination_address` LONGTEXT NULL,
  `carrier` LONGTEXT NULL,
  `shipping_number` LONGTEXT NULL,
  `confirm_flag` BIT(1) NOT NULL DEFAULT b'0',
  `transfer_date` DATETIME(3) NULL,
  `status` INT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/wm/transfer/MesWmTransferLineDO.java
CREATE TABLE IF NOT EXISTS `mes_wm_transfer_line` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `transfer_id` BIGINT NULL,
  `material_stock_id` BIGINT NULL,
  `item_id` BIGINT NULL,
  `quantity` DECIMAL(24,6) NULL,
  `batch_id` BIGINT NULL,
  `from_warehouse_id` BIGINT NULL,
  `from_location_id` BIGINT NULL,
  `from_area_id` BIGINT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_batch_id (tenant_id,`batch_id`,deleted),
  KEY idx_from_area_id (tenant_id,`from_area_id`,deleted),
  KEY idx_from_location_id (tenant_id,`from_location_id`,deleted),
  KEY idx_from_warehouse_id (tenant_id,`from_warehouse_id`,deleted),
  KEY idx_item_id (tenant_id,`item_id`,deleted),
  KEY idx_material_stock_id (tenant_id,`material_stock_id`,deleted),
  KEY idx_transfer_id (tenant_id,`transfer_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/wm/warehouse/MesWmWarehouseAreaDO.java
CREATE TABLE IF NOT EXISTS `mes_wm_warehouse_area` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `code` VARCHAR(255) NULL,
  `name` VARCHAR(255) NULL,
  `location_id` BIGINT NULL,
  `area` DECIMAL(24,6) NULL,
  `max_load` DECIMAL(24,6) NULL,
  `position_x` INT NULL,
  `position_y` INT NULL,
  `position_z` INT NULL,
  `status` INT NULL,
  `frozen` BIT(1) NOT NULL DEFAULT b'0',
  `allow_item_mixing` BIT(1) NOT NULL DEFAULT b'0',
  `allow_batch_mixing` BIT(1) NOT NULL DEFAULT b'0',
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_location_id (tenant_id,`location_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/wm/warehouse/MesWmWarehouseDO.java
CREATE TABLE IF NOT EXISTS `mes_wm_warehouse` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `code` VARCHAR(255) NULL,
  `name` VARCHAR(255) NULL,
  `address` LONGTEXT NULL,
  `area` DECIMAL(24,6) NULL,
  `charge_user_id` BIGINT NULL,
  `frozen` BIT(1) NOT NULL DEFAULT b'0',
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_charge_user_id (tenant_id,`charge_user_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/wm/warehouse/MesWmWarehouseLocationDO.java
CREATE TABLE IF NOT EXISTS `mes_wm_warehouse_location` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `code` VARCHAR(255) NULL,
  `name` VARCHAR(255) NULL,
  `warehouse_id` BIGINT NULL,
  `area` DECIMAL(24,6) NULL,
  `frozen` BIT(1) NOT NULL DEFAULT b'0',
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_warehouse_id (tenant_id,`warehouse_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-pay/src/main/java/cn/iocoder/yudao/module/pay/dal/dataobject/app/PayAppDO.java
CREATE TABLE IF NOT EXISTS `pay_app` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `app_key` LONGTEXT NULL,
  `name` VARCHAR(255) NULL,
  `status` INT NULL,
  `remark` LONGTEXT NULL,
  `order_notify_url` LONGTEXT NULL,
  `refund_notify_url` LONGTEXT NULL,
  `transfer_notify_url` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-pay/src/main/java/cn/iocoder/yudao/module/pay/dal/dataobject/channel/PayChannelDO.java
CREATE TABLE IF NOT EXISTS `pay_channel` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `code` VARCHAR(255) NULL,
  `status` INT NULL,
  `fee_rate` DECIMAL(24,6) NULL,
  `remark` LONGTEXT NULL,
  `app_id` BIGINT NULL,
  `config` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_app_id (tenant_id,`app_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-pay/src/main/java/cn/iocoder/yudao/module/pay/dal/dataobject/demo/PayDemoOrderDO.java
CREATE TABLE IF NOT EXISTS `pay_demo_order` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `user_id` BIGINT NULL,
  `spu_id` BIGINT NULL,
  `spu_name` VARCHAR(255) NULL,
  `price` INT NULL,
  `pay_status` BIT(1) NOT NULL DEFAULT b'0',
  `pay_order_id` BIGINT NULL,
  `pay_time` DATETIME(3) NULL,
  `pay_channel_code` VARCHAR(255) NULL,
  `pay_refund_id` BIGINT NULL,
  `refund_price` INT NULL,
  `refund_time` DATETIME(3) NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_pay_order_id (tenant_id,`pay_order_id`,deleted),
  KEY idx_pay_refund_id (tenant_id,`pay_refund_id`,deleted),
  KEY idx_spu_id (tenant_id,`spu_id`,deleted),
  KEY idx_user_id (tenant_id,`user_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-pay/src/main/java/cn/iocoder/yudao/module/pay/dal/dataobject/demo/PayDemoWithdrawDO.java
CREATE TABLE IF NOT EXISTS `pay_demo_withdraw` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `subject` LONGTEXT NULL,
  `price` INT NULL,
  `user_account` LONGTEXT NULL,
  `user_name` VARCHAR(255) NULL,
  `type` INT NULL,
  `status` INT NULL,
  `pay_transfer_id` BIGINT NULL,
  `transfer_channel_code` VARCHAR(255) NULL,
  `transfer_time` DATETIME(3) NULL,
  `transfer_error_msg` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_pay_transfer_id (tenant_id,`pay_transfer_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-pay/src/main/java/cn/iocoder/yudao/module/pay/dal/dataobject/notify/PayNotifyLogDO.java
CREATE TABLE IF NOT EXISTS `pay_notify_log` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `task_id` BIGINT NULL,
  `notify_times` INT NULL,
  `response` LONGTEXT NULL,
  `status` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_task_id (tenant_id,`task_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-pay/src/main/java/cn/iocoder/yudao/module/pay/dal/dataobject/notify/PayNotifyTaskDO.java
CREATE TABLE IF NOT EXISTS `pay_notify_task` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `app_id` BIGINT NULL,
  `type` INT NULL,
  `data_id` BIGINT NULL,
  `merchant_order_id` LONGTEXT NULL,
  `merchant_refund_id` LONGTEXT NULL,
  `merchant_transfer_id` LONGTEXT NULL,
  `status` INT NULL,
  `next_notify_time` DATETIME(3) NULL,
  `last_execute_time` DATETIME(3) NULL,
  `notify_times` INT NULL,
  `max_notify_times` INT NULL,
  `notify_url` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_app_id (tenant_id,`app_id`,deleted),
  KEY idx_data_id (tenant_id,`data_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-pay/src/main/java/cn/iocoder/yudao/module/pay/dal/dataobject/order/PayOrderDO.java
CREATE TABLE IF NOT EXISTS `pay_order` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `app_id` BIGINT NULL,
  `channel_id` BIGINT NULL,
  `channel_code` VARCHAR(255) NULL,
  `user_id` BIGINT NULL,
  `user_type` INT NULL,
  `merchant_order_id` LONGTEXT NULL,
  `subject` LONGTEXT NULL,
  `body` LONGTEXT NULL,
  `notify_url` LONGTEXT NULL,
  `price` INT NULL,
  `channel_fee_rate` DECIMAL(24,6) NULL,
  `channel_fee_price` INT NULL,
  `status` INT NULL,
  `user_ip` LONGTEXT NULL,
  `expire_time` DATETIME(3) NULL,
  `success_time` DATETIME(3) NULL,
  `extension_id` BIGINT NULL,
  `no` VARCHAR(255) NULL,
  `refund_price` INT NULL,
  `channel_user_id` LONGTEXT NULL,
  `channel_order_no` VARCHAR(255) NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_app_id (tenant_id,`app_id`,deleted),
  KEY idx_channel_id (tenant_id,`channel_id`,deleted),
  KEY idx_extension_id (tenant_id,`extension_id`,deleted),
  KEY idx_user_id (tenant_id,`user_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-pay/src/main/java/cn/iocoder/yudao/module/pay/dal/dataobject/order/PayOrderExtensionDO.java
CREATE TABLE IF NOT EXISTS `pay_order_extension` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `no` VARCHAR(255) NULL,
  `order_id` BIGINT NULL,
  `channel_id` BIGINT NULL,
  `channel_code` VARCHAR(255) NULL,
  `user_ip` LONGTEXT NULL,
  `status` INT NULL,
  `channel_extras` LONGTEXT NULL,
  `channel_error_code` VARCHAR(255) NULL,
  `channel_error_msg` LONGTEXT NULL,
  `channel_notify_data` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_channel_id (tenant_id,`channel_id`,deleted),
  KEY idx_order_id (tenant_id,`order_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-pay/src/main/java/cn/iocoder/yudao/module/pay/dal/dataobject/refund/PayRefundDO.java
CREATE TABLE IF NOT EXISTS `pay_refund` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `no` VARCHAR(255) NULL,
  `app_id` BIGINT NULL,
  `channel_id` BIGINT NULL,
  `channel_code` VARCHAR(255) NULL,
  `order_id` BIGINT NULL,
  `order_no` VARCHAR(255) NULL,
  `user_id` BIGINT NULL,
  `user_type` INT NULL,
  `merchant_order_id` LONGTEXT NULL,
  `merchant_refund_id` LONGTEXT NULL,
  `notify_url` LONGTEXT NULL,
  `status` INT NULL,
  `pay_price` INT NULL,
  `refund_price` INT NULL,
  `reason` LONGTEXT NULL,
  `user_ip` LONGTEXT NULL,
  `channel_order_no` VARCHAR(255) NULL,
  `channel_refund_no` VARCHAR(255) NULL,
  `success_time` DATETIME(3) NULL,
  `channel_error_code` VARCHAR(255) NULL,
  `channel_error_msg` LONGTEXT NULL,
  `channel_notify_data` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_app_id (tenant_id,`app_id`,deleted),
  KEY idx_channel_id (tenant_id,`channel_id`,deleted),
  KEY idx_order_id (tenant_id,`order_id`,deleted),
  KEY idx_user_id (tenant_id,`user_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-pay/src/main/java/cn/iocoder/yudao/module/pay/dal/dataobject/transfer/PayTransferDO.java
CREATE TABLE IF NOT EXISTS `pay_transfer` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `no` VARCHAR(255) NULL,
  `app_id` BIGINT NULL,
  `channel_id` BIGINT NULL,
  `channel_code` VARCHAR(255) NULL,
  `user_id` BIGINT NULL,
  `user_type` INT NULL,
  `merchant_transfer_id` LONGTEXT NULL,
  `subject` LONGTEXT NULL,
  `price` INT NULL,
  `user_account` LONGTEXT NULL,
  `user_name` VARCHAR(255) NULL,
  `status` INT NULL,
  `success_time` DATETIME(3) NULL,
  `notify_url` LONGTEXT NULL,
  `user_ip` LONGTEXT NULL,
  `channel_extras` LONGTEXT NULL,
  `channel_transfer_no` VARCHAR(255) NULL,
  `channel_error_code` VARCHAR(255) NULL,
  `channel_error_msg` LONGTEXT NULL,
  `channel_notify_data` LONGTEXT NULL,
  `channel_package_info` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_app_id (tenant_id,`app_id`,deleted),
  KEY idx_channel_id (tenant_id,`channel_id`,deleted),
  KEY idx_user_id (tenant_id,`user_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-pay/src/main/java/cn/iocoder/yudao/module/pay/dal/dataobject/wallet/PayWalletDO.java
CREATE TABLE IF NOT EXISTS `pay_wallet` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `user_id` BIGINT NULL,
  `user_type` INT NULL,
  `balance` INT NULL,
  `freeze_price` INT NULL,
  `total_expense` INT NULL,
  `total_recharge` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_user_id (tenant_id,`user_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-pay/src/main/java/cn/iocoder/yudao/module/pay/dal/dataobject/wallet/PayWalletRechargeDO.java
CREATE TABLE IF NOT EXISTS `pay_wallet_recharge` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `wallet_id` BIGINT NULL,
  `total_price` INT NULL,
  `pay_price` INT NULL,
  `bonus_price` INT NULL,
  `package_id` BIGINT NULL,
  `pay_status` BIT(1) NOT NULL DEFAULT b'0',
  `pay_order_id` BIGINT NULL,
  `pay_channel_code` VARCHAR(255) NULL,
  `pay_time` DATETIME(3) NULL,
  `pay_refund_id` BIGINT NULL,
  `refund_total_price` INT NULL,
  `refund_pay_price` INT NULL,
  `refund_bonus_price` INT NULL,
  `refund_time` DATETIME(3) NULL,
  `refund_status` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_package_id (tenant_id,`package_id`,deleted),
  KEY idx_pay_order_id (tenant_id,`pay_order_id`,deleted),
  KEY idx_pay_refund_id (tenant_id,`pay_refund_id`,deleted),
  KEY idx_wallet_id (tenant_id,`wallet_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-pay/src/main/java/cn/iocoder/yudao/module/pay/dal/dataobject/wallet/PayWalletRechargePackageDO.java
CREATE TABLE IF NOT EXISTS `pay_wallet_recharge_package` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(255) NULL,
  `pay_price` INT NULL,
  `bonus_price` INT NULL,
  `status` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-pay/src/main/java/cn/iocoder/yudao/module/pay/dal/dataobject/wallet/PayWalletTransactionDO.java
CREATE TABLE IF NOT EXISTS `pay_wallet_transaction` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `no` VARCHAR(255) NULL,
  `wallet_id` BIGINT NULL,
  `biz_type` INT NULL,
  `biz_id` LONGTEXT NULL,
  `title` VARCHAR(255) NULL,
  `price` INT NULL,
  `balance` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_wallet_id (tenant_id,`wallet_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-member/src/main/java/cn/iocoder/yudao/module/member/dal/dataobject/address/MemberAddressDO.java
CREATE TABLE IF NOT EXISTS `member_address` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `user_id` BIGINT NULL,
  `name` VARCHAR(255) NULL,
  `mobile` VARCHAR(255) NULL,
  `area_id` BIGINT NULL,
  `detail_address` LONGTEXT NULL,
  `default_status` BIT(1) NOT NULL DEFAULT b'0',
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_area_id (tenant_id,`area_id`,deleted),
  KEY idx_user_id (tenant_id,`user_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-member/src/main/java/cn/iocoder/yudao/module/member/dal/dataobject/config/MemberConfigDO.java
CREATE TABLE IF NOT EXISTS `member_config` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `point_trade_deduct_enable` BIT(1) NOT NULL DEFAULT b'0',
  `point_trade_deduct_unit_price` INT NULL,
  `point_trade_deduct_max_price` INT NULL,
  `point_trade_give_point` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-member/src/main/java/cn/iocoder/yudao/module/member/dal/dataobject/group/MemberGroupDO.java
CREATE TABLE IF NOT EXISTS `member_group` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(255) NULL,
  `remark` LONGTEXT NULL,
  `status` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-member/src/main/java/cn/iocoder/yudao/module/member/dal/dataobject/level/MemberExperienceRecordDO.java
CREATE TABLE IF NOT EXISTS `member_experience_record` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `user_id` BIGINT NULL,
  `biz_type` INT NULL,
  `biz_id` LONGTEXT NULL,
  `title` VARCHAR(255) NULL,
  `description` LONGTEXT NULL,
  `experience` INT NULL,
  `total_experience` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_user_id (tenant_id,`user_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-member/src/main/java/cn/iocoder/yudao/module/member/dal/dataobject/level/MemberLevelDO.java
CREATE TABLE IF NOT EXISTS `member_level` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(255) NULL,
  `level` INT NULL,
  `experience` INT NULL,
  `discount_percent` INT NULL,
  `icon` LONGTEXT NULL,
  `background_url` LONGTEXT NULL,
  `status` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-member/src/main/java/cn/iocoder/yudao/module/member/dal/dataobject/level/MemberLevelRecordDO.java
CREATE TABLE IF NOT EXISTS `member_level_record` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `user_id` BIGINT NULL,
  `level_id` BIGINT NULL,
  `level` INT NULL,
  `discount_percent` INT NULL,
  `experience` INT NULL,
  `user_experience` INT NULL,
  `remark` LONGTEXT NULL,
  `description` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_level_id (tenant_id,`level_id`,deleted),
  KEY idx_user_id (tenant_id,`user_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-member/src/main/java/cn/iocoder/yudao/module/member/dal/dataobject/point/MemberPointRecordDO.java
CREATE TABLE IF NOT EXISTS `member_point_record` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `user_id` BIGINT NULL,
  `biz_id` LONGTEXT NULL,
  `biz_type` INT NULL,
  `title` VARCHAR(255) NULL,
  `description` LONGTEXT NULL,
  `point` INT NULL,
  `total_point` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_user_id (tenant_id,`user_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-member/src/main/java/cn/iocoder/yudao/module/member/dal/dataobject/signin/MemberSignInConfigDO.java
CREATE TABLE IF NOT EXISTS `member_sign_in_config` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `day` INT NULL,
  `point` INT NULL,
  `experience` INT NULL,
  `status` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-member/src/main/java/cn/iocoder/yudao/module/member/dal/dataobject/signin/MemberSignInRecordDO.java
CREATE TABLE IF NOT EXISTS `member_sign_in_record` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `user_id` BIGINT NULL,
  `day` INT NULL,
  `point` INT NULL,
  `experience` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_user_id (tenant_id,`user_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-member/src/main/java/cn/iocoder/yudao/module/member/dal/dataobject/tag/MemberTagDO.java
CREATE TABLE IF NOT EXISTS `member_tag` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(255) NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-member/src/main/java/cn/iocoder/yudao/module/member/dal/dataobject/user/MemberUserDO.java
CREATE TABLE IF NOT EXISTS `member_user` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `mobile` VARCHAR(255) NULL,
  `email` VARCHAR(255) NULL,
  `password` LONGTEXT NULL,
  `status` INT NULL,
  `register_ip` LONGTEXT NULL,
  `register_terminal` INT NULL,
  `login_ip` LONGTEXT NULL,
  `login_date` DATETIME(3) NULL,
  `nickname` VARCHAR(255) NULL,
  `avatar` LONGTEXT NULL,
  `name` VARCHAR(255) NULL,
  `sex` INT NULL,
  `birthday` DATETIME(3) NULL,
  `area_id` INT NULL,
  `mark` LONGTEXT NULL,
  `point` INT NULL,
  `tag_ids` LONGTEXT NULL,
  `level_id` BIGINT NULL,
  `experience` INT NULL,
  `group_id` BIGINT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_area_id (tenant_id,`area_id`,deleted),
  KEY idx_group_id (tenant_id,`group_id`,deleted),
  KEY idx_level_id (tenant_id,`level_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mp/src/main/java/cn/iocoder/yudao/module/mp/dal/dataobject/account/MpAccountDO.java
CREATE TABLE IF NOT EXISTS `mp_account` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(255) NULL,
  `account` LONGTEXT NULL,
  `app_id` LONGTEXT NULL,
  `app_secret` LONGTEXT NULL,
  `token` LONGTEXT NULL,
  `aes_key` LONGTEXT NULL,
  `qr_code_url` LONGTEXT NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mp/src/main/java/cn/iocoder/yudao/module/mp/dal/dataobject/material/MpMaterialDO.java
CREATE TABLE IF NOT EXISTS `mp_material` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `account_id` BIGINT NULL,
  `app_id` LONGTEXT NULL,
  `media_id` LONGTEXT NULL,
  `type` VARCHAR(255) NULL,
  `permanent` BIT(1) NOT NULL DEFAULT b'0',
  `url` LONGTEXT NULL,
  `name` VARCHAR(255) NULL,
  `mp_url` LONGTEXT NULL,
  `title` VARCHAR(255) NULL,
  `introduction` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_account_id (tenant_id,`account_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mp/src/main/java/cn/iocoder/yudao/module/mp/dal/dataobject/menu/MpMenuDO.java
CREATE TABLE IF NOT EXISTS `mp_menu` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `account_id` BIGINT NULL,
  `app_id` LONGTEXT NULL,
  `name` VARCHAR(255) NULL,
  `menu_key` LONGTEXT NULL,
  `parent_id` BIGINT NULL,
  `type` VARCHAR(255) NULL,
  `url` LONGTEXT NULL,
  `mini_program_app_id` LONGTEXT NULL,
  `mini_program_page_path` LONGTEXT NULL,
  `article_id` LONGTEXT NULL,
  `reply_message_type` LONGTEXT NULL,
  `reply_content` LONGTEXT NULL,
  `reply_media_id` LONGTEXT NULL,
  `reply_media_url` LONGTEXT NULL,
  `reply_title` LONGTEXT NULL,
  `reply_description` LONGTEXT NULL,
  `reply_thumb_media_id` LONGTEXT NULL,
  `reply_thumb_media_url` LONGTEXT NULL,
  `reply_articles` LONGTEXT NULL,
  `reply_music_url` LONGTEXT NULL,
  `reply_hq_music_url` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_account_id (tenant_id,`account_id`,deleted),
  KEY idx_parent_id (tenant_id,`parent_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mp/src/main/java/cn/iocoder/yudao/module/mp/dal/dataobject/message/MpAutoReplyDO.java
CREATE TABLE IF NOT EXISTS `mp_auto_reply` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `account_id` BIGINT NULL,
  `app_id` LONGTEXT NULL,
  `type` INT NULL,
  `request_keyword` LONGTEXT NULL,
  `request_match` INT NULL,
  `request_message_type` LONGTEXT NULL,
  `response_message_type` LONGTEXT NULL,
  `response_content` LONGTEXT NULL,
  `response_media_id` LONGTEXT NULL,
  `response_media_url` LONGTEXT NULL,
  `response_title` LONGTEXT NULL,
  `response_description` LONGTEXT NULL,
  `response_thumb_media_id` LONGTEXT NULL,
  `response_thumb_media_url` LONGTEXT NULL,
  `response_articles` LONGTEXT NULL,
  `response_music_url` LONGTEXT NULL,
  `response_hq_music_url` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_account_id (tenant_id,`account_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mp/src/main/java/cn/iocoder/yudao/module/mp/dal/dataobject/message/MpMessageDO.java
CREATE TABLE IF NOT EXISTS `mp_message` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `msg_id` BIGINT NULL,
  `account_id` BIGINT NULL,
  `app_id` LONGTEXT NULL,
  `user_id` BIGINT NULL,
  `openid` LONGTEXT NULL,
  `type` VARCHAR(255) NULL,
  `send_from` INT NULL,
  `content` LONGTEXT NULL,
  `media_id` LONGTEXT NULL,
  `media_url` LONGTEXT NULL,
  `recognition` LONGTEXT NULL,
  `format` LONGTEXT NULL,
  `title` VARCHAR(255) NULL,
  `description` LONGTEXT NULL,
  `thumb_media_id` LONGTEXT NULL,
  `thumb_media_url` LONGTEXT NULL,
  `url` LONGTEXT NULL,
  `location_x` DECIMAL(24,6) NULL,
  `location_y` DECIMAL(24,6) NULL,
  `scale` DECIMAL(24,6) NULL,
  `label` LONGTEXT NULL,
  `articles` LONGTEXT NULL,
  `music_url` LONGTEXT NULL,
  `hq_music_url` LONGTEXT NULL,
  `event` LONGTEXT NULL,
  `event_key` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_account_id (tenant_id,`account_id`,deleted),
  KEY idx_msg_id (tenant_id,`msg_id`,deleted),
  KEY idx_user_id (tenant_id,`user_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mp/src/main/java/cn/iocoder/yudao/module/mp/dal/dataobject/message/MpMessageTemplateDO.java
CREATE TABLE IF NOT EXISTS `mp_message_template` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `account_id` BIGINT NULL,
  `app_id` LONGTEXT NULL,
  `template_id` LONGTEXT NULL,
  `title` VARCHAR(255) NULL,
  `content` LONGTEXT NULL,
  `example` LONGTEXT NULL,
  `primary_industry` LONGTEXT NULL,
  `deputy_industry` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_account_id (tenant_id,`account_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mp/src/main/java/cn/iocoder/yudao/module/mp/dal/dataobject/tag/MpTagDO.java
CREATE TABLE IF NOT EXISTS `mp_tag` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `tag_id` BIGINT NULL,
  `name` VARCHAR(255) NULL,
  `count` INT NULL,
  `account_id` BIGINT NULL,
  `app_id` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_account_id (tenant_id,`account_id`,deleted),
  KEY idx_tag_id (tenant_id,`tag_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mp/src/main/java/cn/iocoder/yudao/module/mp/dal/dataobject/user/MpUserDO.java
CREATE TABLE IF NOT EXISTS `mp_user` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `openid` LONGTEXT NULL,
  `union_id` LONGTEXT NULL,
  `subscribe_status` INT NULL,
  `subscribe_time` DATETIME(3) NULL,
  `unsubscribe_time` DATETIME(3) NULL,
  `nickname` VARCHAR(255) NULL,
  `head_image_url` LONGTEXT NULL,
  `language` LONGTEXT NULL,
  `country` LONGTEXT NULL,
  `province` LONGTEXT NULL,
  `city` LONGTEXT NULL,
  `remark` LONGTEXT NULL,
  `tag_ids` LONGTEXT NULL,
  `account_id` BIGINT NULL,
  `app_id` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_account_id (tenant_id,`account_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-im/src/main/java/cn/iocoder/yudao/module/im/dal/dataobject/channel/ImChannelDO.java
CREATE TABLE IF NOT EXISTS `im_channel` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `code` VARCHAR(255) NULL,
  `name` VARCHAR(255) NULL,
  `avatar` LONGTEXT NULL,
  `sort` INT NULL,
  `status` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-im/src/main/java/cn/iocoder/yudao/module/im/dal/dataobject/channel/ImChannelMaterialDO.java
CREATE TABLE IF NOT EXISTS `im_channel_material` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `channel_id` BIGINT NULL,
  `type` INT NULL,
  `title` VARCHAR(255) NULL,
  `cover_url` LONGTEXT NULL,
  `summary` LONGTEXT NULL,
  `content` LONGTEXT NULL,
  `url` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_channel_id (tenant_id,`channel_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-im/src/main/java/cn/iocoder/yudao/module/im/dal/dataobject/conversation/ImConversationReadDO.java
CREATE TABLE IF NOT EXISTS `im_conversation_read` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `user_id` BIGINT NULL,
  `conversation_type` INT NULL,
  `target_id` BIGINT NULL,
  `message_id` BIGINT NULL,
  `read_time` DATETIME(3) NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_message_id (tenant_id,`message_id`,deleted),
  KEY idx_target_id (tenant_id,`target_id`,deleted),
  KEY idx_user_id (tenant_id,`user_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-im/src/main/java/cn/iocoder/yudao/module/im/dal/dataobject/face/ImFacePackDO.java
CREATE TABLE IF NOT EXISTS `im_face_pack` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(255) NULL,
  `icon` LONGTEXT NULL,
  `sort` INT NULL,
  `status` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-im/src/main/java/cn/iocoder/yudao/module/im/dal/dataobject/face/ImFacePackItemDO.java
CREATE TABLE IF NOT EXISTS `im_face_pack_item` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `pack_id` BIGINT NULL,
  `url` LONGTEXT NULL,
  `name` VARCHAR(255) NULL,
  `width` INT NULL,
  `height` INT NULL,
  `sort` INT NULL,
  `status` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_pack_id (tenant_id,`pack_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-im/src/main/java/cn/iocoder/yudao/module/im/dal/dataobject/face/ImFaceUserItemDO.java
CREATE TABLE IF NOT EXISTS `im_face_user_item` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `user_id` BIGINT NULL,
  `url` LONGTEXT NULL,
  `name` VARCHAR(255) NULL,
  `width` INT NULL,
  `height` INT NULL,
  `sort` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_user_id (tenant_id,`user_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-im/src/main/java/cn/iocoder/yudao/module/im/dal/dataobject/friend/ImFriendDO.java
CREATE TABLE IF NOT EXISTS `im_friend` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `user_id` BIGINT NULL,
  `friend_user_id` BIGINT NULL,
  `silent` BIT(1) NOT NULL DEFAULT b'0',
  `display_name` VARCHAR(255) NULL,
  `add_source` INT NULL,
  `pinned` BIT(1) NOT NULL DEFAULT b'0',
  `blocked` BIT(1) NOT NULL DEFAULT b'0',
  `status` INT NULL,
  `add_time` DATETIME(3) NULL,
  `delete_time` DATETIME(3) NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_friend_user_id (tenant_id,`friend_user_id`,deleted),
  KEY idx_user_id (tenant_id,`user_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-im/src/main/java/cn/iocoder/yudao/module/im/dal/dataobject/friend/ImFriendRequestDO.java
CREATE TABLE IF NOT EXISTS `im_friend_request` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `from_user_id` BIGINT NULL,
  `to_user_id` BIGINT NULL,
  `apply_content` LONGTEXT NULL,
  `display_name` VARCHAR(255) NULL,
  `add_source` INT NULL,
  `handle_result` INT NULL,
  `handle_content` LONGTEXT NULL,
  `handle_time` DATETIME(3) NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_from_user_id (tenant_id,`from_user_id`,deleted),
  KEY idx_to_user_id (tenant_id,`to_user_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-im/src/main/java/cn/iocoder/yudao/module/im/dal/dataobject/group/ImGroupDO.java
CREATE TABLE IF NOT EXISTS `im_group` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(255) NULL,
  `owner_user_id` BIGINT NULL,
  `avatar` LONGTEXT NULL,
  `notice` LONGTEXT NULL,
  `join_approval` BIT(1) NOT NULL DEFAULT b'0',
  `banned` BIT(1) NOT NULL DEFAULT b'0',
  `banned_reason` LONGTEXT NULL,
  `banned_time` DATETIME(3) NULL,
  `status` INT NULL,
  `dissolved_time` DATETIME(3) NULL,
  `muted_all` BIT(1) NOT NULL DEFAULT b'0',
  `pinned_message_ids` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_owner_user_id (tenant_id,`owner_user_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-im/src/main/java/cn/iocoder/yudao/module/im/dal/dataobject/group/ImGroupMemberDO.java
CREATE TABLE IF NOT EXISTS `im_group_member` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `group_id` BIGINT NULL,
  `user_id` BIGINT NULL,
  `display_user_name` VARCHAR(255) NULL,
  `group_remark` LONGTEXT NULL,
  `silent` BIT(1) NOT NULL DEFAULT b'0',
  `status` INT NULL,
  `role` INT NULL,
  `join_time` DATETIME(3) NULL,
  `add_source` INT NULL,
  `inviter_user_id` BIGINT NULL,
  `quit_time` DATETIME(3) NULL,
  `mute_end_time` DATETIME(3) NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_group_id (tenant_id,`group_id`,deleted),
  KEY idx_inviter_user_id (tenant_id,`inviter_user_id`,deleted),
  KEY idx_user_id (tenant_id,`user_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-im/src/main/java/cn/iocoder/yudao/module/im/dal/dataobject/group/ImGroupRequestDO.java
CREATE TABLE IF NOT EXISTS `im_group_request` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `group_id` BIGINT NULL,
  `user_id` BIGINT NULL,
  `inviter_user_id` BIGINT NULL,
  `apply_content` LONGTEXT NULL,
  `add_source` INT NULL,
  `handle_result` INT NULL,
  `handle_user_id` BIGINT NULL,
  `handle_content` LONGTEXT NULL,
  `handle_time` DATETIME(3) NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_group_id (tenant_id,`group_id`,deleted),
  KEY idx_handle_user_id (tenant_id,`handle_user_id`,deleted),
  KEY idx_inviter_user_id (tenant_id,`inviter_user_id`,deleted),
  KEY idx_user_id (tenant_id,`user_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-im/src/main/java/cn/iocoder/yudao/module/im/dal/dataobject/message/ImChannelMessageDO.java
CREATE TABLE IF NOT EXISTS `im_channel_message` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `channel_id` BIGINT NULL,
  `material_id` BIGINT NULL,
  `type` INT NULL,
  `content` LONGTEXT NULL,
  `receiver_user_ids` LONGTEXT NULL,
  `send_time` DATETIME(3) NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_channel_id (tenant_id,`channel_id`,deleted),
  KEY idx_material_id (tenant_id,`material_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-im/src/main/java/cn/iocoder/yudao/module/im/dal/dataobject/message/ImGroupMessageDO.java
CREATE TABLE IF NOT EXISTS `im_group_message` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `client_message_id` LONGTEXT NULL,
  `sender_id` BIGINT NULL,
  `group_id` BIGINT NULL,
  `type` INT NULL,
  `content` LONGTEXT NULL,
  `status` INT NULL,
  `send_time` DATETIME(3) NULL,
  `receiver_user_ids` LONGTEXT NULL,
  `at_user_ids` LONGTEXT NULL,
  `receipt_status` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_group_id (tenant_id,`group_id`,deleted),
  KEY idx_sender_id (tenant_id,`sender_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-im/src/main/java/cn/iocoder/yudao/module/im/dal/dataobject/message/ImPrivateMessageDO.java
CREATE TABLE IF NOT EXISTS `im_private_message` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `client_message_id` LONGTEXT NULL,
  `sender_id` BIGINT NULL,
  `receiver_id` BIGINT NULL,
  `type` INT NULL,
  `content` LONGTEXT NULL,
  `status` INT NULL,
  `receipt_status` INT NULL,
  `send_time` DATETIME(3) NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_receiver_id (tenant_id,`receiver_id`,deleted),
  KEY idx_sender_id (tenant_id,`sender_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-im/src/main/java/cn/iocoder/yudao/module/im/dal/dataobject/rtc/ImRtcCallDO.java
CREATE TABLE IF NOT EXISTS `im_rtc_call` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `room` LONGTEXT NULL,
  `conversation_type` INT NULL,
  `media_type` INT NULL,
  `inviter_user_id` BIGINT NULL,
  `group_id` BIGINT NULL,
  `status` INT NULL,
  `end_reason` INT NULL,
  `start_time` DATETIME(3) NULL,
  `accept_time` DATETIME(3) NULL,
  `end_time` DATETIME(3) NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_group_id (tenant_id,`group_id`,deleted),
  KEY idx_inviter_user_id (tenant_id,`inviter_user_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-im/src/main/java/cn/iocoder/yudao/module/im/dal/dataobject/rtc/ImRtcParticipantDO.java
CREATE TABLE IF NOT EXISTS `im_rtc_participant` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `call_id` BIGINT NULL,
  `room` LONGTEXT NULL,
  `user_id` BIGINT NULL,
  `role` INT NULL,
  `status` INT NULL,
  `invite_time` DATETIME(3) NULL,
  `accept_time` DATETIME(3) NULL,
  `leave_time` DATETIME(3) NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_call_id (tenant_id,`call_id`,deleted),
  KEY idx_user_id (tenant_id,`user_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-im/src/main/java/cn/iocoder/yudao/module/im/dal/dataobject/sensitiveword/ImSensitiveWordDO.java
CREATE TABLE IF NOT EXISTS `im_sensitive_word` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `word` LONGTEXT NULL,
  `status` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-ai/src/main/java/cn/iocoder/yudao/module/ai/dal/dataobject/chat/AiChatConversationDO.java
CREATE TABLE IF NOT EXISTS `ai_chat_conversation` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `user_id` BIGINT NULL,
  `title` VARCHAR(255) NULL,
  `pinned` BIT(1) NOT NULL DEFAULT b'0',
  `pinned_time` DATETIME(3) NULL,
  `role_id` BIGINT NULL,
  `model_id` BIGINT NULL,
  `model` VARCHAR(255) NULL,
  `system_message` LONGTEXT NULL,
  `temperature` DECIMAL(24,6) NULL,
  `max_tokens` INT NULL,
  `max_contexts` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_model_id (tenant_id,`model_id`,deleted),
  KEY idx_role_id (tenant_id,`role_id`,deleted),
  KEY idx_user_id (tenant_id,`user_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-ai/src/main/java/cn/iocoder/yudao/module/ai/dal/dataobject/chat/AiChatMessageDO.java
CREATE TABLE IF NOT EXISTS `ai_chat_message` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `conversation_id` BIGINT NULL,
  `reply_id` BIGINT NULL,
  `type` VARCHAR(255) NULL,
  `user_id` BIGINT NULL,
  `role_id` BIGINT NULL,
  `model` VARCHAR(255) NULL,
  `model_id` BIGINT NULL,
  `content` LONGTEXT NULL,
  `reasoning_content` LONGTEXT NULL,
  `use_context` BIT(1) NOT NULL DEFAULT b'0',
  `segment_ids` LONGTEXT NULL,
  `web_search_pages` LONGTEXT NULL,
  `attachment_urls` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_conversation_id (tenant_id,`conversation_id`,deleted),
  KEY idx_model_id (tenant_id,`model_id`,deleted),
  KEY idx_reply_id (tenant_id,`reply_id`,deleted),
  KEY idx_role_id (tenant_id,`role_id`,deleted),
  KEY idx_user_id (tenant_id,`user_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-ai/src/main/java/cn/iocoder/yudao/module/ai/dal/dataobject/image/AiImageDO.java
CREATE TABLE IF NOT EXISTS `ai_image` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `user_id` BIGINT NULL,
  `prompt` LONGTEXT NULL,
  `platform` VARCHAR(255) NULL,
  `model_id` BIGINT NULL,
  `model` VARCHAR(255) NULL,
  `width` INT NULL,
  `height` INT NULL,
  `status` INT NULL,
  `finish_time` DATETIME(3) NULL,
  `error_message` LONGTEXT NULL,
  `pic_url` LONGTEXT NULL,
  `public_status` BIT(1) NOT NULL DEFAULT b'0',
  `options` LONGTEXT NULL,
  `buttons` LONGTEXT NULL,
  `task_id` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_model_id (tenant_id,`model_id`,deleted),
  KEY idx_user_id (tenant_id,`user_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-ai/src/main/java/cn/iocoder/yudao/module/ai/dal/dataobject/knowledge/AiKnowledgeDO.java
CREATE TABLE IF NOT EXISTS `ai_knowledge` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(255) NULL,
  `description` LONGTEXT NULL,
  `embedding_model_id` BIGINT NULL,
  `embedding_model` LONGTEXT NULL,
  `top_k` INT NULL,
  `similarity_threshold` DECIMAL(24,6) NULL,
  `status` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_embedding_model_id (tenant_id,`embedding_model_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-ai/src/main/java/cn/iocoder/yudao/module/ai/dal/dataobject/knowledge/AiKnowledgeDocumentDO.java
CREATE TABLE IF NOT EXISTS `ai_knowledge_document` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `knowledge_id` BIGINT NULL,
  `name` VARCHAR(255) NULL,
  `url` LONGTEXT NULL,
  `content` LONGTEXT NULL,
  `content_length` INT NULL,
  `tokens` INT NULL,
  `segment_max_tokens` INT NULL,
  `retrieval_count` INT NULL,
  `status` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_knowledge_id (tenant_id,`knowledge_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-ai/src/main/java/cn/iocoder/yudao/module/ai/dal/dataobject/knowledge/AiKnowledgeSegmentDO.java
CREATE TABLE IF NOT EXISTS `ai_knowledge_segment` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `knowledge_id` BIGINT NULL,
  `document_id` BIGINT NULL,
  `content` LONGTEXT NULL,
  `content_length` INT NULL,
  `vector_id` LONGTEXT NULL,
  `tokens` INT NULL,
  `retrieval_count` INT NULL,
  `status` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_document_id (tenant_id,`document_id`,deleted),
  KEY idx_knowledge_id (tenant_id,`knowledge_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-ai/src/main/java/cn/iocoder/yudao/module/ai/dal/dataobject/mindmap/AiMindMapDO.java
CREATE TABLE IF NOT EXISTS `ai_mind_map` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `user_id` BIGINT NULL,
  `platform` VARCHAR(255) NULL,
  `model_id` BIGINT NULL,
  `model` VARCHAR(255) NULL,
  `prompt` LONGTEXT NULL,
  `generated_content` LONGTEXT NULL,
  `error_message` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_model_id (tenant_id,`model_id`,deleted),
  KEY idx_user_id (tenant_id,`user_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-ai/src/main/java/cn/iocoder/yudao/module/ai/dal/dataobject/model/AiApiKeyDO.java
CREATE TABLE IF NOT EXISTS `ai_api_key` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(255) NULL,
  `api_key` LONGTEXT NULL,
  `platform` VARCHAR(255) NULL,
  `url` LONGTEXT NULL,
  `status` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-ai/src/main/java/cn/iocoder/yudao/module/ai/dal/dataobject/model/AiChatRoleDO.java
CREATE TABLE IF NOT EXISTS `ai_chat_role` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(255) NULL,
  `avatar` LONGTEXT NULL,
  `category` LONGTEXT NULL,
  `description` LONGTEXT NULL,
  `system_message` LONGTEXT NULL,
  `user_id` BIGINT NULL,
  `model_id` BIGINT NULL,
  `knowledge_ids` LONGTEXT NULL,
  `tool_ids` LONGTEXT NULL,
  `mcp_client_names` LONGTEXT NULL,
  `public_status` BIT(1) NOT NULL DEFAULT b'0',
  `sort` INT NULL,
  `status` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_model_id (tenant_id,`model_id`,deleted),
  KEY idx_user_id (tenant_id,`user_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-ai/src/main/java/cn/iocoder/yudao/module/ai/dal/dataobject/model/AiModelDO.java
CREATE TABLE IF NOT EXISTS `ai_model` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `key_id` BIGINT NULL,
  `name` VARCHAR(255) NULL,
  `model` VARCHAR(255) NULL,
  `platform` VARCHAR(255) NULL,
  `type` INT NULL,
  `sort` INT NULL,
  `status` INT NULL,
  `temperature` DECIMAL(24,6) NULL,
  `max_tokens` INT NULL,
  `max_contexts` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_key_id (tenant_id,`key_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-ai/src/main/java/cn/iocoder/yudao/module/ai/dal/dataobject/model/AiToolDO.java
CREATE TABLE IF NOT EXISTS `ai_tool` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(255) NULL,
  `description` LONGTEXT NULL,
  `status` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-ai/src/main/java/cn/iocoder/yudao/module/ai/dal/dataobject/music/AiMusicDO.java
CREATE TABLE IF NOT EXISTS `ai_music` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `user_id` BIGINT NULL,
  `title` VARCHAR(255) NULL,
  `lyric` LONGTEXT NULL,
  `image_url` LONGTEXT NULL,
  `audio_url` LONGTEXT NULL,
  `video_url` LONGTEXT NULL,
  `status` INT NULL,
  `generate_mode` INT NULL,
  `description` LONGTEXT NULL,
  `platform` VARCHAR(255) NULL,
  `model` VARCHAR(255) NULL,
  `tags` LONGTEXT NULL,
  `duration` DECIMAL(24,6) NULL,
  `public_status` BIT(1) NOT NULL DEFAULT b'0',
  `task_id` LONGTEXT NULL,
  `error_message` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_user_id (tenant_id,`user_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-ai/src/main/java/cn/iocoder/yudao/module/ai/dal/dataobject/workflow/AiWorkflowDO.java
CREATE TABLE IF NOT EXISTS `ai_workflow` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(255) NULL,
  `code` VARCHAR(255) NULL,
  `graph` LONGTEXT NULL,
  `remark` LONGTEXT NULL,
  `status` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-ai/src/main/java/cn/iocoder/yudao/module/ai/dal/dataobject/write/AiWriteDO.java
CREATE TABLE IF NOT EXISTS `ai_write` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `user_id` BIGINT NULL,
  `type` INT NULL,
  `platform` VARCHAR(255) NULL,
  `model_id` BIGINT NULL,
  `model` VARCHAR(255) NULL,
  `prompt` LONGTEXT NULL,
  `generated_content` LONGTEXT NULL,
  `original_content` LONGTEXT NULL,
  `length` INT NULL,
  `format` INT NULL,
  `tone` INT NULL,
  `language` INT NULL,
  `error_message` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_model_id (tenant_id,`model_id`,deleted),
  KEY idx_user_id (tenant_id,`user_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mall/yudao-module-product/src/main/java/cn/iocoder/yudao/module/product/dal/dataobject/brand/ProductBrandDO.java
CREATE TABLE IF NOT EXISTS `product_brand` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(255) NULL,
  `pic_url` LONGTEXT NULL,
  `sort` INT NULL,
  `description` LONGTEXT NULL,
  `status` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mall/yudao-module-product/src/main/java/cn/iocoder/yudao/module/product/dal/dataobject/category/ProductCategoryDO.java
CREATE TABLE IF NOT EXISTS `product_category` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `parent_id` BIGINT NULL,
  `name` VARCHAR(255) NULL,
  `pic_url` LONGTEXT NULL,
  `sort` INT NULL,
  `status` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_parent_id (tenant_id,`parent_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mall/yudao-module-product/src/main/java/cn/iocoder/yudao/module/product/dal/dataobject/comment/ProductCommentDO.java
CREATE TABLE IF NOT EXISTS `product_comment` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `user_id` BIGINT NULL,
  `user_nickname` LONGTEXT NULL,
  `user_avatar` LONGTEXT NULL,
  `anonymous` BIT(1) NOT NULL DEFAULT b'0',
  `order_id` BIGINT NULL,
  `order_item_id` BIGINT NULL,
  `spu_id` BIGINT NULL,
  `spu_name` VARCHAR(255) NULL,
  `sku_id` BIGINT NULL,
  `sku_pic_url` LONGTEXT NULL,
  `sku_properties` LONGTEXT NULL,
  `visible` BIT(1) NOT NULL DEFAULT b'0',
  `scores` INT NULL,
  `description_scores` INT NULL,
  `benefit_scores` INT NULL,
  `content` LONGTEXT NULL,
  `pic_urls` LONGTEXT NULL,
  `reply_status` BIT(1) NOT NULL DEFAULT b'0',
  `reply_user_id` BIGINT NULL,
  `reply_content` LONGTEXT NULL,
  `reply_time` DATETIME(3) NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_order_id (tenant_id,`order_id`,deleted),
  KEY idx_order_item_id (tenant_id,`order_item_id`,deleted),
  KEY idx_reply_user_id (tenant_id,`reply_user_id`,deleted),
  KEY idx_sku_id (tenant_id,`sku_id`,deleted),
  KEY idx_spu_id (tenant_id,`spu_id`,deleted),
  KEY idx_user_id (tenant_id,`user_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mall/yudao-module-product/src/main/java/cn/iocoder/yudao/module/product/dal/dataobject/favorite/ProductFavoriteDO.java
CREATE TABLE IF NOT EXISTS `product_favorite` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `user_id` BIGINT NULL,
  `spu_id` BIGINT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_spu_id (tenant_id,`spu_id`,deleted),
  KEY idx_user_id (tenant_id,`user_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mall/yudao-module-product/src/main/java/cn/iocoder/yudao/module/product/dal/dataobject/history/ProductBrowseHistoryDO.java
CREATE TABLE IF NOT EXISTS `product_browse_history` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `spu_id` BIGINT NULL,
  `user_id` BIGINT NULL,
  `user_deleted` BIT(1) NOT NULL DEFAULT b'0',
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_spu_id (tenant_id,`spu_id`,deleted),
  KEY idx_user_id (tenant_id,`user_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mall/yudao-module-product/src/main/java/cn/iocoder/yudao/module/product/dal/dataobject/property/ProductPropertyDO.java
CREATE TABLE IF NOT EXISTS `product_property` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(255) NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mall/yudao-module-product/src/main/java/cn/iocoder/yudao/module/product/dal/dataobject/property/ProductPropertyValueDO.java
CREATE TABLE IF NOT EXISTS `product_property_value` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `property_id` BIGINT NULL,
  `name` VARCHAR(255) NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_property_id (tenant_id,`property_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mall/yudao-module-product/src/main/java/cn/iocoder/yudao/module/product/dal/dataobject/sku/ProductSkuDO.java
CREATE TABLE IF NOT EXISTS `product_sku` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `spu_id` BIGINT NULL,
  `properties` LONGTEXT NULL,
  `price` INT NULL,
  `market_price` INT NULL,
  `cost_price` INT NULL,
  `bar_code` VARCHAR(255) NULL,
  `pic_url` LONGTEXT NULL,
  `stock` INT NULL,
  `weight` DECIMAL(24,6) NULL,
  `volume` DECIMAL(24,6) NULL,
  `first_brokerage_price` INT NULL,
  `second_brokerage_price` INT NULL,
  `sales_count` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_spu_id (tenant_id,`spu_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mall/yudao-module-product/src/main/java/cn/iocoder/yudao/module/product/dal/dataobject/spu/ProductSpuDO.java
CREATE TABLE IF NOT EXISTS `product_spu` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(255) NULL,
  `keyword` LONGTEXT NULL,
  `introduction` LONGTEXT NULL,
  `description` LONGTEXT NULL,
  `category_id` BIGINT NULL,
  `brand_id` BIGINT NULL,
  `pic_url` LONGTEXT NULL,
  `slider_pic_urls` LONGTEXT NULL,
  `sort` INT NULL,
  `status` INT NULL,
  `spec_type` BIT(1) NOT NULL DEFAULT b'0',
  `price` INT NULL,
  `market_price` INT NULL,
  `cost_price` INT NULL,
  `stock` INT NULL,
  `delivery_types` LONGTEXT NULL,
  `delivery_template_id` BIGINT NULL,
  `give_integral` INT NULL,
  `sub_commission_type` BIT(1) NOT NULL DEFAULT b'0',
  `sales_count` INT NULL,
  `virtual_sales_count` INT NULL,
  `browse_count` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_brand_id (tenant_id,`brand_id`,deleted),
  KEY idx_category_id (tenant_id,`category_id`,deleted),
  KEY idx_delivery_template_id (tenant_id,`delivery_template_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mall/yudao-module-promotion/src/main/java/cn/iocoder/yudao/module/promotion/dal/dataobject/article/ArticleCategoryDO.java
CREATE TABLE IF NOT EXISTS `promotion_article_category` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(255) NULL,
  `pic_url` LONGTEXT NULL,
  `status` INT NULL,
  `sort` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mall/yudao-module-promotion/src/main/java/cn/iocoder/yudao/module/promotion/dal/dataobject/article/ArticleDO.java
CREATE TABLE IF NOT EXISTS `promotion_article` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `category_id` BIGINT NULL,
  `spu_id` BIGINT NULL,
  `title` VARCHAR(255) NULL,
  `author` LONGTEXT NULL,
  `pic_url` LONGTEXT NULL,
  `introduction` LONGTEXT NULL,
  `browse_count` INT NULL,
  `sort` INT NULL,
  `status` INT NULL,
  `recommend_hot` BIT(1) NOT NULL DEFAULT b'0',
  `recommend_banner` BIT(1) NOT NULL DEFAULT b'0',
  `content` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_category_id (tenant_id,`category_id`,deleted),
  KEY idx_spu_id (tenant_id,`spu_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mall/yudao-module-promotion/src/main/java/cn/iocoder/yudao/module/promotion/dal/dataobject/banner/BannerDO.java
CREATE TABLE IF NOT EXISTS `promotion_banner` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `title` VARCHAR(255) NULL,
  `url` LONGTEXT NULL,
  `pic_url` LONGTEXT NULL,
  `sort` INT NULL,
  `status` INT NULL,
  `position` INT NULL,
  `memo` LONGTEXT NULL,
  `browse_count` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mall/yudao-module-promotion/src/main/java/cn/iocoder/yudao/module/promotion/dal/dataobject/bargain/BargainActivityDO.java
CREATE TABLE IF NOT EXISTS `promotion_bargain_activity` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(255) NULL,
  `start_time` DATETIME(3) NULL,
  `end_time` DATETIME(3) NULL,
  `status` INT NULL,
  `spu_id` BIGINT NULL,
  `sku_id` BIGINT NULL,
  `bargain_first_price` INT NULL,
  `bargain_min_price` INT NULL,
  `stock` INT NULL,
  `total_stock` INT NULL,
  `help_max_count` INT NULL,
  `bargain_count` INT NULL,
  `total_limit_count` INT NULL,
  `random_min_price` INT NULL,
  `random_max_price` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_sku_id (tenant_id,`sku_id`,deleted),
  KEY idx_spu_id (tenant_id,`spu_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mall/yudao-module-promotion/src/main/java/cn/iocoder/yudao/module/promotion/dal/dataobject/bargain/BargainHelpDO.java
CREATE TABLE IF NOT EXISTS `promotion_bargain_help` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `activity_id` BIGINT NULL,
  `record_id` BIGINT NULL,
  `user_id` BIGINT NULL,
  `reduce_price` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_activity_id (tenant_id,`activity_id`,deleted),
  KEY idx_record_id (tenant_id,`record_id`,deleted),
  KEY idx_user_id (tenant_id,`user_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mall/yudao-module-promotion/src/main/java/cn/iocoder/yudao/module/promotion/dal/dataobject/bargain/BargainRecordDO.java
CREATE TABLE IF NOT EXISTS `promotion_bargain_record` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `user_id` BIGINT NULL,
  `activity_id` BIGINT NULL,
  `spu_id` BIGINT NULL,
  `sku_id` BIGINT NULL,
  `bargain_first_price` INT NULL,
  `bargain_price` INT NULL,
  `status` INT NULL,
  `end_time` DATETIME(3) NULL,
  `order_id` BIGINT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_activity_id (tenant_id,`activity_id`,deleted),
  KEY idx_order_id (tenant_id,`order_id`,deleted),
  KEY idx_sku_id (tenant_id,`sku_id`,deleted),
  KEY idx_spu_id (tenant_id,`spu_id`,deleted),
  KEY idx_user_id (tenant_id,`user_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mall/yudao-module-promotion/src/main/java/cn/iocoder/yudao/module/promotion/dal/dataobject/combination/CombinationActivityDO.java
CREATE TABLE IF NOT EXISTS `promotion_combination_activity` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(255) NULL,
  `spu_id` BIGINT NULL,
  `total_limit_count` INT NULL,
  `single_limit_count` INT NULL,
  `start_time` DATETIME(3) NULL,
  `end_time` DATETIME(3) NULL,
  `user_size` INT NULL,
  `virtual_group` BIT(1) NOT NULL DEFAULT b'0',
  `status` INT NULL,
  `limit_duration` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_spu_id (tenant_id,`spu_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mall/yudao-module-promotion/src/main/java/cn/iocoder/yudao/module/promotion/dal/dataobject/combination/CombinationProductDO.java
CREATE TABLE IF NOT EXISTS `promotion_combination_product` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `activity_id` BIGINT NULL,
  `spu_id` BIGINT NULL,
  `sku_id` BIGINT NULL,
  `combination_price` INT NULL,
  `activity_status` INT NULL,
  `activity_start_time` DATETIME(3) NULL,
  `activity_end_time` DATETIME(3) NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_activity_id (tenant_id,`activity_id`,deleted),
  KEY idx_sku_id (tenant_id,`sku_id`,deleted),
  KEY idx_spu_id (tenant_id,`spu_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mall/yudao-module-promotion/src/main/java/cn/iocoder/yudao/module/promotion/dal/dataobject/combination/CombinationRecordDO.java
CREATE TABLE IF NOT EXISTS `promotion_combination_record` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `activity_id` BIGINT NULL,
  `combination_price` INT NULL,
  `spu_id` BIGINT NULL,
  `spu_name` VARCHAR(255) NULL,
  `pic_url` LONGTEXT NULL,
  `sku_id` BIGINT NULL,
  `count` INT NULL,
  `user_id` BIGINT NULL,
  `nickname` VARCHAR(255) NULL,
  `avatar` LONGTEXT NULL,
  `head_id` BIGINT NULL,
  `status` INT NULL,
  `order_id` BIGINT NULL,
  `user_size` INT NULL,
  `user_count` INT NULL,
  `virtual_group` BIT(1) NOT NULL DEFAULT b'0',
  `expire_time` DATETIME(3) NULL,
  `start_time` DATETIME(3) NULL,
  `end_time` DATETIME(3) NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_activity_id (tenant_id,`activity_id`,deleted),
  KEY idx_head_id (tenant_id,`head_id`,deleted),
  KEY idx_order_id (tenant_id,`order_id`,deleted),
  KEY idx_sku_id (tenant_id,`sku_id`,deleted),
  KEY idx_spu_id (tenant_id,`spu_id`,deleted),
  KEY idx_user_id (tenant_id,`user_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mall/yudao-module-promotion/src/main/java/cn/iocoder/yudao/module/promotion/dal/dataobject/coupon/CouponDO.java
CREATE TABLE IF NOT EXISTS `promotion_coupon` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `template_id` BIGINT NULL,
  `name` VARCHAR(255) NULL,
  `status` INT NULL,
  `user_id` BIGINT NULL,
  `take_type` INT NULL,
  `use_price` INT NULL,
  `valid_start_time` DATETIME(3) NULL,
  `valid_end_time` DATETIME(3) NULL,
  `product_scope` INT NULL,
  `product_scope_values` LONGTEXT NULL,
  `discount_type` INT NULL,
  `discount_percent` INT NULL,
  `discount_price` INT NULL,
  `discount_limit_price` INT NULL,
  `use_order_id` BIGINT NULL,
  `use_time` DATETIME(3) NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_template_id (tenant_id,`template_id`,deleted),
  KEY idx_use_order_id (tenant_id,`use_order_id`,deleted),
  KEY idx_user_id (tenant_id,`user_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mall/yudao-module-promotion/src/main/java/cn/iocoder/yudao/module/promotion/dal/dataobject/coupon/CouponTemplateDO.java
CREATE TABLE IF NOT EXISTS `promotion_coupon_template` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(255) NULL,
  `description` LONGTEXT NULL,
  `status` INT NULL,
  `total_count` INT NULL,
  `take_limit_count` INT NULL,
  `take_type` INT NULL,
  `use_price` INT NULL,
  `product_scope` INT NULL,
  `product_scope_values` LONGTEXT NULL,
  `validity_type` INT NULL,
  `valid_start_time` DATETIME(3) NULL,
  `valid_end_time` DATETIME(3) NULL,
  `fixed_start_term` INT NULL,
  `fixed_end_term` INT NULL,
  `discount_type` INT NULL,
  `discount_percent` INT NULL,
  `discount_price` INT NULL,
  `discount_limit_price` INT NULL,
  `take_count` INT NULL,
  `use_count` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mall/yudao-module-promotion/src/main/java/cn/iocoder/yudao/module/promotion/dal/dataobject/discount/DiscountActivityDO.java
CREATE TABLE IF NOT EXISTS `promotion_discount_activity` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(255) NULL,
  `status` INT NULL,
  `start_time` DATETIME(3) NULL,
  `end_time` DATETIME(3) NULL,
  `remark` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mall/yudao-module-promotion/src/main/java/cn/iocoder/yudao/module/promotion/dal/dataobject/discount/DiscountProductDO.java
CREATE TABLE IF NOT EXISTS `promotion_discount_product` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `activity_id` BIGINT NULL,
  `spu_id` BIGINT NULL,
  `sku_id` BIGINT NULL,
  `discount_type` INT NULL,
  `discount_percent` INT NULL,
  `discount_price` INT NULL,
  `activity_name` VARCHAR(255) NULL,
  `activity_status` INT NULL,
  `activity_start_time` DATETIME(3) NULL,
  `activity_end_time` DATETIME(3) NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_activity_id (tenant_id,`activity_id`,deleted),
  KEY idx_sku_id (tenant_id,`sku_id`,deleted),
  KEY idx_spu_id (tenant_id,`spu_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mall/yudao-module-promotion/src/main/java/cn/iocoder/yudao/module/promotion/dal/dataobject/diy/DiyPageDO.java
CREATE TABLE IF NOT EXISTS `promotion_diy_page` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `template_id` BIGINT NULL,
  `name` VARCHAR(255) NULL,
  `remark` LONGTEXT NULL,
  `preview_pic_urls` LONGTEXT NULL,
  `property` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_template_id (tenant_id,`template_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mall/yudao-module-promotion/src/main/java/cn/iocoder/yudao/module/promotion/dal/dataobject/diy/DiyTemplateDO.java
CREATE TABLE IF NOT EXISTS `promotion_diy_template` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(255) NULL,
  `used` BIT(1) NOT NULL DEFAULT b'0',
  `used_time` DATETIME(3) NULL,
  `remark` LONGTEXT NULL,
  `preview_pic_urls` LONGTEXT NULL,
  `property` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mall/yudao-module-promotion/src/main/java/cn/iocoder/yudao/module/promotion/dal/dataobject/kefu/KeFuConversationDO.java
CREATE TABLE IF NOT EXISTS `promotion_kefu_conversation` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `user_id` BIGINT NULL,
  `last_message_time` DATETIME(3) NULL,
  `last_message_content` LONGTEXT NULL,
  `last_message_content_type` INT NULL,
  `admin_pinned` BIT(1) NOT NULL DEFAULT b'0',
  `user_deleted` BIT(1) NOT NULL DEFAULT b'0',
  `admin_deleted` BIT(1) NOT NULL DEFAULT b'0',
  `admin_unread_message_count` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_user_id (tenant_id,`user_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mall/yudao-module-promotion/src/main/java/cn/iocoder/yudao/module/promotion/dal/dataobject/kefu/KeFuMessageDO.java
CREATE TABLE IF NOT EXISTS `promotion_kefu_message` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `conversation_id` BIGINT NULL,
  `sender_id` BIGINT NULL,
  `sender_type` INT NULL,
  `receiver_id` BIGINT NULL,
  `receiver_type` INT NULL,
  `content_type` INT NULL,
  `content` LONGTEXT NULL,
  `read_status` BIT(1) NOT NULL DEFAULT b'0',
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_conversation_id (tenant_id,`conversation_id`,deleted),
  KEY idx_receiver_id (tenant_id,`receiver_id`,deleted),
  KEY idx_sender_id (tenant_id,`sender_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mall/yudao-module-promotion/src/main/java/cn/iocoder/yudao/module/promotion/dal/dataobject/point/PointActivityDO.java
CREATE TABLE IF NOT EXISTS `promotion_point_activity` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `spu_id` BIGINT NULL,
  `status` INT NULL,
  `remark` LONGTEXT NULL,
  `sort` INT NULL,
  `stock` INT NULL,
  `total_stock` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_spu_id (tenant_id,`spu_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mall/yudao-module-promotion/src/main/java/cn/iocoder/yudao/module/promotion/dal/dataobject/point/PointProductDO.java
CREATE TABLE IF NOT EXISTS `promotion_point_product` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `activity_id` BIGINT NULL,
  `spu_id` BIGINT NULL,
  `sku_id` BIGINT NULL,
  `count` INT NULL,
  `point` INT NULL,
  `price` INT NULL,
  `stock` INT NULL,
  `activity_status` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_activity_id (tenant_id,`activity_id`,deleted),
  KEY idx_sku_id (tenant_id,`sku_id`,deleted),
  KEY idx_spu_id (tenant_id,`spu_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mall/yudao-module-promotion/src/main/java/cn/iocoder/yudao/module/promotion/dal/dataobject/reward/RewardActivityDO.java
CREATE TABLE IF NOT EXISTS `promotion_reward_activity` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(255) NULL,
  `status` INT NULL,
  `start_time` DATETIME(3) NULL,
  `end_time` DATETIME(3) NULL,
  `remark` LONGTEXT NULL,
  `condition_type` INT NULL,
  `product_scope` INT NULL,
  `product_scope_values` LONGTEXT NULL,
  `rules` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mall/yudao-module-promotion/src/main/java/cn/iocoder/yudao/module/promotion/dal/dataobject/seckill/SeckillActivityDO.java
CREATE TABLE IF NOT EXISTS `promotion_seckill_activity` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `spu_id` BIGINT NULL,
  `name` VARCHAR(255) NULL,
  `status` INT NULL,
  `remark` LONGTEXT NULL,
  `start_time` DATETIME(3) NULL,
  `end_time` DATETIME(3) NULL,
  `sort` INT NULL,
  `config_ids` LONGTEXT NULL,
  `total_limit_count` INT NULL,
  `single_limit_count` INT NULL,
  `stock` INT NULL,
  `total_stock` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_spu_id (tenant_id,`spu_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mall/yudao-module-promotion/src/main/java/cn/iocoder/yudao/module/promotion/dal/dataobject/seckill/SeckillConfigDO.java
CREATE TABLE IF NOT EXISTS `promotion_seckill_config` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(255) NULL,
  `start_time` LONGTEXT NULL,
  `end_time` LONGTEXT NULL,
  `slider_pic_urls` LONGTEXT NULL,
  `status` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mall/yudao-module-promotion/src/main/java/cn/iocoder/yudao/module/promotion/dal/dataobject/seckill/SeckillProductDO.java
CREATE TABLE IF NOT EXISTS `promotion_seckill_product` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `activity_id` BIGINT NULL,
  `config_ids` LONGTEXT NULL,
  `spu_id` BIGINT NULL,
  `sku_id` BIGINT NULL,
  `seckill_price` INT NULL,
  `stock` INT NULL,
  `activity_status` INT NULL,
  `activity_start_time` DATETIME(3) NULL,
  `activity_end_time` DATETIME(3) NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_activity_id (tenant_id,`activity_id`,deleted),
  KEY idx_sku_id (tenant_id,`sku_id`,deleted),
  KEY idx_spu_id (tenant_id,`spu_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mall/yudao-module-statistics/src/main/java/cn/iocoder/yudao/module/statistics/dal/dataobject/product/ProductStatisticsDO.java
CREATE TABLE IF NOT EXISTS `product_statistics` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `time` DATE NULL,
  `spu_id` BIGINT NULL,
  `browse_count` INT NULL,
  `browse_user_count` INT NULL,
  `favorite_count` INT NULL,
  `cart_count` INT NULL,
  `order_count` INT NULL,
  `order_pay_count` INT NULL,
  `order_pay_price` INT NULL,
  `after_sale_count` INT NULL,
  `after_sale_refund_price` INT NULL,
  `browse_convert_percent` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_spu_id (tenant_id,`spu_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mall/yudao-module-statistics/src/main/java/cn/iocoder/yudao/module/statistics/dal/dataobject/trade/TradeStatisticsDO.java
CREATE TABLE IF NOT EXISTS `trade_statistics` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `time` DATETIME(3) NULL,
  `order_create_count` INT NULL,
  `order_pay_count` INT NULL,
  `order_pay_price` INT NULL,
  `after_sale_count` INT NULL,
  `after_sale_refund_price` INT NULL,
  `brokerage_settlement_price` INT NULL,
  `wallet_pay_price` INT NULL,
  `recharge_pay_count` INT NULL,
  `recharge_pay_price` INT NULL,
  `recharge_refund_count` INT NULL,
  `recharge_refund_price` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mall/yudao-module-trade/src/main/java/cn/iocoder/yudao/module/trade/dal/dataobject/aftersale/AfterSaleDO.java
CREATE TABLE IF NOT EXISTS `trade_after_sale` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `no` VARCHAR(255) NULL,
  `status` INT NULL,
  `way` INT NULL,
  `type` INT NULL,
  `user_id` BIGINT NULL,
  `apply_reason` LONGTEXT NULL,
  `apply_description` LONGTEXT NULL,
  `apply_pic_urls` LONGTEXT NULL,
  `order_id` BIGINT NULL,
  `order_no` VARCHAR(255) NULL,
  `order_item_id` BIGINT NULL,
  `spu_id` BIGINT NULL,
  `spu_name` VARCHAR(255) NULL,
  `sku_id` BIGINT NULL,
  `properties` LONGTEXT NULL,
  `pic_url` LONGTEXT NULL,
  `count` INT NULL,
  `audit_time` DATETIME(3) NULL,
  `audit_user_id` BIGINT NULL,
  `audit_reason` LONGTEXT NULL,
  `refund_price` INT NULL,
  `pay_refund_id` BIGINT NULL,
  `refund_time` DATETIME(3) NULL,
  `logistics_id` BIGINT NULL,
  `logistics_no` VARCHAR(255) NULL,
  `delivery_time` DATETIME(3) NULL,
  `receive_time` DATETIME(3) NULL,
  `receive_reason` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_audit_user_id (tenant_id,`audit_user_id`,deleted),
  KEY idx_logistics_id (tenant_id,`logistics_id`,deleted),
  KEY idx_order_id (tenant_id,`order_id`,deleted),
  KEY idx_order_item_id (tenant_id,`order_item_id`,deleted),
  KEY idx_pay_refund_id (tenant_id,`pay_refund_id`,deleted),
  KEY idx_sku_id (tenant_id,`sku_id`,deleted),
  KEY idx_spu_id (tenant_id,`spu_id`,deleted),
  KEY idx_user_id (tenant_id,`user_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mall/yudao-module-trade/src/main/java/cn/iocoder/yudao/module/trade/dal/dataobject/aftersale/AfterSaleLogDO.java
CREATE TABLE IF NOT EXISTS `trade_after_sale_log` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `user_id` BIGINT NULL,
  `user_type` INT NULL,
  `after_sale_id` BIGINT NULL,
  `before_status` INT NULL,
  `after_status` INT NULL,
  `operate_type` INT NULL,
  `content` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_after_sale_id (tenant_id,`after_sale_id`,deleted),
  KEY idx_user_id (tenant_id,`user_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mall/yudao-module-trade/src/main/java/cn/iocoder/yudao/module/trade/dal/dataobject/brokerage/BrokerageRecordDO.java
CREATE TABLE IF NOT EXISTS `trade_brokerage_record` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `user_id` BIGINT NULL,
  `biz_id` LONGTEXT NULL,
  `biz_type` INT NULL,
  `title` VARCHAR(255) NULL,
  `description` LONGTEXT NULL,
  `price` INT NULL,
  `total_price` INT NULL,
  `status` INT NULL,
  `frozen_days` INT NULL,
  `unfreeze_time` DATETIME(3) NULL,
  `source_user_level` INT NULL,
  `source_user_id` BIGINT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_source_user_id (tenant_id,`source_user_id`,deleted),
  KEY idx_user_id (tenant_id,`user_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mall/yudao-module-trade/src/main/java/cn/iocoder/yudao/module/trade/dal/dataobject/brokerage/BrokerageUserDO.java
CREATE TABLE IF NOT EXISTS `trade_brokerage_user` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `bind_user_id` BIGINT NULL,
  `bind_user_time` DATETIME(3) NULL,
  `brokerage_enabled` BIT(1) NOT NULL DEFAULT b'0',
  `brokerage_time` DATETIME(3) NULL,
  `brokerage_price` INT NULL,
  `frozen_price` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_bind_user_id (tenant_id,`bind_user_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mall/yudao-module-trade/src/main/java/cn/iocoder/yudao/module/trade/dal/dataobject/brokerage/BrokerageWithdrawDO.java
CREATE TABLE IF NOT EXISTS `trade_brokerage_withdraw` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `user_id` BIGINT NULL,
  `price` INT NULL,
  `fee_price` INT NULL,
  `total_price` INT NULL,
  `type` INT NULL,
  `user_name` VARCHAR(255) NULL,
  `user_account` LONGTEXT NULL,
  `qr_code_url` LONGTEXT NULL,
  `bank_name` VARCHAR(255) NULL,
  `bank_address` LONGTEXT NULL,
  `status` INT NULL,
  `audit_reason` LONGTEXT NULL,
  `audit_time` DATETIME(3) NULL,
  `remark` LONGTEXT NULL,
  `pay_transfer_id` BIGINT NULL,
  `transfer_channel_code` VARCHAR(255) NULL,
  `transfer_time` DATETIME(3) NULL,
  `transfer_error_msg` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_pay_transfer_id (tenant_id,`pay_transfer_id`,deleted),
  KEY idx_user_id (tenant_id,`user_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mall/yudao-module-trade/src/main/java/cn/iocoder/yudao/module/trade/dal/dataobject/cart/CartDO.java
CREATE TABLE IF NOT EXISTS `trade_cart` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `user_id` BIGINT NULL,
  `spu_id` BIGINT NULL,
  `sku_id` BIGINT NULL,
  `count` INT NULL,
  `selected` BIT(1) NOT NULL DEFAULT b'0',
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_sku_id (tenant_id,`sku_id`,deleted),
  KEY idx_spu_id (tenant_id,`spu_id`,deleted),
  KEY idx_user_id (tenant_id,`user_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mall/yudao-module-trade/src/main/java/cn/iocoder/yudao/module/trade/dal/dataobject/config/TradeConfigDO.java
CREATE TABLE IF NOT EXISTS `trade_config` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `after_sale_refund_reasons` LONGTEXT NULL,
  `after_sale_return_reasons` LONGTEXT NULL,
  `delivery_express_free_enabled` BIT(1) NOT NULL DEFAULT b'0',
  `delivery_express_free_price` INT NULL,
  `delivery_pick_up_enabled` BIT(1) NOT NULL DEFAULT b'0',
  `brokerage_enabled` BIT(1) NOT NULL DEFAULT b'0',
  `brokerage_enabled_condition` INT NULL,
  `brokerage_bind_mode` INT NULL,
  `brokerage_poster_urls` LONGTEXT NULL,
  `brokerage_first_percent` INT NULL,
  `brokerage_second_percent` INT NULL,
  `brokerage_withdraw_min_price` INT NULL,
  `brokerage_withdraw_fee_percent` INT NULL,
  `brokerage_frozen_days` INT NULL,
  `brokerage_withdraw_types` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mall/yudao-module-trade/src/main/java/cn/iocoder/yudao/module/trade/dal/dataobject/delivery/DeliveryExpressDO.java
CREATE TABLE IF NOT EXISTS `trade_delivery_express` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `code` VARCHAR(255) NULL,
  `name` VARCHAR(255) NULL,
  `logo` LONGTEXT NULL,
  `sort` INT NULL,
  `status` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mall/yudao-module-trade/src/main/java/cn/iocoder/yudao/module/trade/dal/dataobject/delivery/DeliveryExpressTemplateChargeDO.java
CREATE TABLE IF NOT EXISTS `trade_delivery_express_template_charge` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `template_id` BIGINT NULL,
  `area_ids` LONGTEXT NULL,
  `charge_mode` INT NULL,
  `start_count` DECIMAL(24,6) NULL,
  `start_price` INT NULL,
  `extra_count` DECIMAL(24,6) NULL,
  `extra_price` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_template_id (tenant_id,`template_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mall/yudao-module-trade/src/main/java/cn/iocoder/yudao/module/trade/dal/dataobject/delivery/DeliveryExpressTemplateDO.java
CREATE TABLE IF NOT EXISTS `trade_delivery_express_template` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(255) NULL,
  `charge_mode` INT NULL,
  `sort` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mall/yudao-module-trade/src/main/java/cn/iocoder/yudao/module/trade/dal/dataobject/delivery/DeliveryExpressTemplateFreeDO.java
CREATE TABLE IF NOT EXISTS `trade_delivery_express_template_free` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `template_id` BIGINT NULL,
  `area_ids` LONGTEXT NULL,
  `free_price` INT NULL,
  `free_count` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_template_id (tenant_id,`template_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mall/yudao-module-trade/src/main/java/cn/iocoder/yudao/module/trade/dal/dataobject/delivery/DeliveryPickUpStoreDO.java
CREATE TABLE IF NOT EXISTS `trade_delivery_pick_up_store` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(255) NULL,
  `introduction` LONGTEXT NULL,
  `phone` LONGTEXT NULL,
  `area_id` INT NULL,
  `detail_address` LONGTEXT NULL,
  `logo` LONGTEXT NULL,
  `opening_time` TIME NULL,
  `closing_time` TIME NULL,
  `latitude` DECIMAL(24,6) NULL,
  `longitude` DECIMAL(24,6) NULL,
  `verify_user_ids` LONGTEXT NULL,
  `status` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_area_id (tenant_id,`area_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mall/yudao-module-trade/src/main/java/cn/iocoder/yudao/module/trade/dal/dataobject/order/TradeOrderDO.java
CREATE TABLE IF NOT EXISTS `trade_order` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `no` VARCHAR(255) NULL,
  `type` INT NULL,
  `terminal` INT NULL,
  `user_id` BIGINT NULL,
  `user_ip` LONGTEXT NULL,
  `user_remark` LONGTEXT NULL,
  `status` INT NULL,
  `product_count` INT NULL,
  `finish_time` DATETIME(3) NULL,
  `cancel_time` DATETIME(3) NULL,
  `cancel_type` INT NULL,
  `remark` LONGTEXT NULL,
  `comment_status` BIT(1) NOT NULL DEFAULT b'0',
  `brokerage_user_id` BIGINT NULL,
  `pay_order_id` BIGINT NULL,
  `pay_status` BIT(1) NOT NULL DEFAULT b'0',
  `pay_time` DATETIME(3) NULL,
  `pay_channel_code` VARCHAR(255) NULL,
  `total_price` INT NULL,
  `discount_price` INT NULL,
  `delivery_price` INT NULL,
  `adjust_price` INT NULL,
  `pay_price` INT NULL,
  `delivery_type` INT NULL,
  `logistics_id` BIGINT NULL,
  `logistics_no` VARCHAR(255) NULL,
  `delivery_time` DATETIME(3) NULL,
  `receive_time` DATETIME(3) NULL,
  `receiver_name` VARCHAR(255) NULL,
  `receiver_mobile` LONGTEXT NULL,
  `receiver_area_id` INT NULL,
  `receiver_detail_address` LONGTEXT NULL,
  `pick_up_store_id` BIGINT NULL,
  `pick_up_verify_code` VARCHAR(255) NULL,
  `refund_status` INT NULL,
  `refund_price` INT NULL,
  `coupon_id` BIGINT NULL,
  `coupon_price` INT NULL,
  `use_point` INT NULL,
  `point_price` INT NULL,
  `give_point` INT NULL,
  `refund_point` INT NULL,
  `vip_price` INT NULL,
  `give_coupon_template_counts` LONGTEXT NULL,
  `give_coupon_ids` LONGTEXT NULL,
  `seckill_activity_id` BIGINT NULL,
  `bargain_activity_id` BIGINT NULL,
  `bargain_record_id` BIGINT NULL,
  `combination_activity_id` BIGINT NULL,
  `combination_head_id` BIGINT NULL,
  `combination_record_id` BIGINT NULL,
  `point_activity_id` BIGINT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_bargain_activity_id (tenant_id,`bargain_activity_id`,deleted),
  KEY idx_bargain_record_id (tenant_id,`bargain_record_id`,deleted),
  KEY idx_brokerage_user_id (tenant_id,`brokerage_user_id`,deleted),
  KEY idx_combination_activity_id (tenant_id,`combination_activity_id`,deleted),
  KEY idx_combination_head_id (tenant_id,`combination_head_id`,deleted),
  KEY idx_combination_record_id (tenant_id,`combination_record_id`,deleted),
  KEY idx_coupon_id (tenant_id,`coupon_id`,deleted),
  KEY idx_logistics_id (tenant_id,`logistics_id`,deleted),
  KEY idx_pay_order_id (tenant_id,`pay_order_id`,deleted),
  KEY idx_pick_up_store_id (tenant_id,`pick_up_store_id`,deleted),
  KEY idx_point_activity_id (tenant_id,`point_activity_id`,deleted),
  KEY idx_receiver_area_id (tenant_id,`receiver_area_id`,deleted),
  KEY idx_seckill_activity_id (tenant_id,`seckill_activity_id`,deleted),
  KEY idx_user_id (tenant_id,`user_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mall/yudao-module-trade/src/main/java/cn/iocoder/yudao/module/trade/dal/dataobject/order/TradeOrderItemDO.java
CREATE TABLE IF NOT EXISTS `trade_order_item` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `user_id` BIGINT NULL,
  `order_id` BIGINT NULL,
  `cart_id` BIGINT NULL,
  `spu_id` BIGINT NULL,
  `spu_name` VARCHAR(255) NULL,
  `sku_id` BIGINT NULL,
  `properties` LONGTEXT NULL,
  `pic_url` LONGTEXT NULL,
  `count` INT NULL,
  `comment_status` BIT(1) NOT NULL DEFAULT b'0',
  `price` INT NULL,
  `discount_price` INT NULL,
  `delivery_price` INT NULL,
  `adjust_price` INT NULL,
  `pay_price` INT NULL,
  `coupon_price` INT NULL,
  `point_price` INT NULL,
  `use_point` INT NULL,
  `give_point` INT NULL,
  `vip_price` INT NULL,
  `after_sale_id` BIGINT NULL,
  `after_sale_status` INT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_after_sale_id (tenant_id,`after_sale_id`,deleted),
  KEY idx_cart_id (tenant_id,`cart_id`,deleted),
  KEY idx_order_id (tenant_id,`order_id`,deleted),
  KEY idx_sku_id (tenant_id,`sku_id`,deleted),
  KEY idx_spu_id (tenant_id,`spu_id`,deleted),
  KEY idx_user_id (tenant_id,`user_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source: yudao-module-mall/yudao-module-trade/src/main/java/cn/iocoder/yudao/module/trade/dal/dataobject/order/TradeOrderLogDO.java
CREATE TABLE IF NOT EXISTS `trade_order_log` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `user_id` BIGINT NULL,
  `user_type` INT NULL,
  `order_id` BIGINT NULL,
  `before_status` INT NULL,
  `after_status` INT NULL,
  `operate_type` INT NULL,
  `content` LONGTEXT NULL,
  `creator` VARCHAR(64) NULL DEFAULT '',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updater` VARCHAR(64) NULL DEFAULT '',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted` BIT(1) NOT NULL DEFAULT b'0',
  `tenant_id` BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_tenant_created (tenant_id,deleted,create_time),
  KEY idx_order_id (tenant_id,`order_id`,deleted),
  KEY idx_user_id (tenant_id,`user_id`,deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
