SET NAMES utf8mb4;
-- Restrict the demo role to actual native IoT descendants; numeric ID ranges contain other modules.
UPDATE system_role_menu rm JOIN system_role r ON r.id=rm.role_id JOIN system_menu m ON m.id=rm.menu_id
SET rm.deleted=1 WHERE r.tenant_id=1 AND r.code='work_demo' AND rm.menu_id BETWEEN 860 AND 979
AND m.id NOT IN (860,861,862,868,874,885,891,901,902,903,904,905,932,938,939,942)
AND m.permission NOT LIKE 'iot:%';
INSERT INTO system_role_menu (role_id,menu_id,creator,updater,deleted,tenant_id)
SELECT r.id,m.id,'1','1',0,r.tenant_id FROM system_role r JOIN system_menu m
ON (m.permission IN ('ai1:session:my','iot:device:property-query','iot:device:message-query','iot:alert-record:process'))
WHERE r.code='work_demo' AND r.tenant_id=1 AND r.deleted=0 AND m.deleted=0
AND NOT EXISTS (SELECT 1 FROM system_role_menu rm WHERE rm.role_id=r.id AND rm.menu_id=m.id AND rm.deleted=0);
