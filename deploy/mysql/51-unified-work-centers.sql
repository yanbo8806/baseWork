SET NAMES utf8mb4;
-- Keep native pages and permissions; move each presentation overview under its own center.
UPDATE system_menu SET name='AI 智能中心',sort=4,component_name='WorkAiCenter' WHERE id=930000;
UPDATE system_menu SET name='工作总览',parent_id=930000,path='overview',sort=0 WHERE id=920100;
UPDATE system_menu SET path='reports' WHERE id=930100;
UPDATE system_menu SET name='物联运营中心',sort=5,component_name='WorkIotCenter' WHERE id=860;
UPDATE system_menu SET name='运营总览',parent_id=860,path='overview',sort=0 WHERE id=920200;
UPDATE system_menu SET path='demo',component='work/iot/scenarios',component_name='WorkIotScenarios',sort=3 WHERE id=931010;
UPDATE system_menu SET name='统计分析',sort=4 WHERE id=904;
UPDATE system_menu SET sort=2 WHERE id=861;
INSERT INTO system_menu (id,name,permission,type,sort,parent_id,path,icon,component,component_name,status,visible,keep_alive,always_show,creator,updater,deleted) VALUES
(931020,'视频监控','iot:device:query',2,1,860,'video','ep:video-camera','work/iot/video','WorkIotVideo',0,1,1,1,'1','1',0),
(931021,'通信设备模拟','work:iot:query',2,9,860,'connectivity-demo','ep:connection','work/iot/demo','WorkConnectivityDemo',0,1,1,1,'1','1',0)
ON DUPLICATE KEY UPDATE id=id;
INSERT INTO system_role_menu (role_id,menu_id,creator,updater,deleted,tenant_id)
SELECT r.id,m.id,'1','1',0,r.tenant_id FROM system_role r JOIN system_menu m ON m.id IN (931020,931021)
WHERE r.code='work_demo' AND r.tenant_id=1 AND r.deleted=0
AND NOT EXISTS(SELECT 1 FROM system_role_menu rm WHERE rm.role_id=r.id AND rm.menu_id=m.id AND rm.deleted=0);
