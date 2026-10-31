INSERT INTO system_menu (id,name,permission,type,sort,parent_id,path,icon,component,component_name,status,visible,keep_alive,always_show,creator,updater,deleted) VALUES
(931101,'设备影子查询','iot:device:shadow-query',3,90,868,'','','','',0,1,1,1,'1','1',0),
(931102,'设备影子修改','iot:device:shadow-update',3,91,868,'','','','',0,1,1,1,'1','1',0),
(931103,'设备连接信息','iot:device:auth-info',3,92,868,'','','','',0,1,1,1,'1','1',0)
ON DUPLICATE KEY UPDATE id=id;
INSERT INTO system_role_menu (role_id,menu_id,creator,updater,deleted,tenant_id)
SELECT r.id,931101,'1','1',0,r.tenant_id FROM system_role r WHERE r.code='work_demo' AND r.tenant_id=1 AND r.deleted=0
AND NOT EXISTS(SELECT 1 FROM system_role_menu rm WHERE rm.role_id=r.id AND rm.menu_id=931101 AND rm.deleted=0);
