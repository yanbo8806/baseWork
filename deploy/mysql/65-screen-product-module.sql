SET NAMES utf8mb4;
-- A separate, opt-in module. Do not grant it to existing customer packages.
INSERT INTO system_menu (id,name,permission,type,sort,parent_id,path,icon,component,component_name,status,visible,keep_alive,always_show)
VALUES
 (971000,'独立客户大屏','',1,31,0,'screen','ep:monitor','','',0,b'1',b'1',b'1'),
 (971001,'大屏与数据管理','screen:instance:query',2,1,971000,'instances','ep:data-board','screen/instances/index','WorkScreenInstances',0,b'1',b'0',b'1'),
 (971002,'创建独立大屏','screen:instance:create',3,1,971001,'','','','',0,b'1',b'1',b'1'),
 (971003,'维护大屏数据','screen:instance:update',3,2,971001,'','','','',0,b'1',b'1',b'1'),
 (971004,'发布与撤回','screen:instance:publish',3,3,971001,'','','','',0,b'1',b'1',b'1'),
 (971005,'实例成员授权','screen:instance:share',3,4,971001,'','','','',0,b'1',b'1',b'1'),
 (971006,'归档与恢复','screen:instance:archive',3,5,971001,'','','','',0,b'1',b'1',b'1'),
 (971007,'客响运营产品','screen:product:telecom-v1',3,6,971001,'','','','',0,b'1',b'1',b'1');

ALTER TABLE work_screen_instance
  ADD COLUMN lifecycle VARCHAR(20) NOT NULL DEFAULT 'draft' AFTER data_kind,
  ADD KEY idx_screen_tenant_product (tenant_id,product,lifecycle);

CREATE TABLE work_screen_member (
  tenant_id BIGINT NOT NULL,
  instance_id CHAR(36) NOT NULL,
  user_id BIGINT NOT NULL,
  access_role VARCHAR(20) NOT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (tenant_id,instance_id,user_id),
  KEY idx_screen_member_user (tenant_id,user_id,instance_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='显式授权的本企业大屏成员；不自动共享既有实例';
