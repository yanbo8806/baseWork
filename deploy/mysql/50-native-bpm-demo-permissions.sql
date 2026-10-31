-- Give the demo user the native personal process entry, preserving administrative permissions.
INSERT INTO system_role_menu (role_id,menu_id,creator,updater,deleted,tenant_id)
SELECT r.id,m.id,'1','1',0,r.tenant_id FROM system_role r JOIN system_menu m ON m.id IN (148,163,753,164,165,177,166,167,179)
WHERE r.code='work_demo' AND r.tenant_id=1 AND r.deleted=0 AND m.deleted=0
AND NOT EXISTS (SELECT 1 FROM system_role_menu rm WHERE rm.role_id=r.id AND rm.menu_id=m.id AND rm.deleted=0);
