SET NAMES utf8mb4;
INSERT INTO system_menu (id,name,permission,type,sort,parent_id,path,icon,component,component_name,status,visible,keep_alive,always_show,creator,updater,deleted) VALUES
(920100,'AI 智能中心','',2,4,0,'/work-ai','ep:magic-stick','work/ai/index','WorkAi',0,b'1',b'1',b'1','1','1',b'0'),
(920101,'经营分析','work:ai:query',3,1,920100,'','','','',0,b'1',b'1',b'1','1','1',b'0'),
(920102,'生成报告','work:ai:generate',3,2,920100,'','','','',0,b'1',b'1',b'1','1','1',b'0'),
(920200,'IoT 设备中心','',2,5,0,'/work-iot','ep:connection','work/iot/index','WorkIot',0,b'1',b'1',b'1','1','1',b'0'),
(920201,'设备查询','work:iot:query',3,1,920200,'','','','',0,b'1',b'1',b'1','1','1',b'0'),
(920202,'设备模拟','work:iot:simulate',3,2,920200,'','','','',0,b'1',b'1',b'1','1','1',b'0'),
(920203,'告警处理','work:iot:acknowledge',3,3,920200,'','','','',0,b'1',b'1',b'1','1','1',b'0'),
(920300,'移动工作台','',2,6,0,'/work-mobile','ep:cellphone','work/mobile/index','WorkMobile',0,b'1',b'1',b'1','1','1',b'0'),
(920301,'移动客户查询','work:mobile:query',3,1,920300,'','','','',0,b'1',b'1',b'1','1','1',b'0'),
(920302,'移动拜访','work:mobile:visit',3,2,920300,'','','','',0,b'1',b'1',b'1','1','1',b'0')
ON DUPLICATE KEY UPDATE id=id;
-- Only extend the explicitly created demo role. Do not change unrelated enterprise roles.
INSERT INTO system_role_menu (role_id,menu_id,creator,updater,deleted,tenant_id)
SELECT r.id,m.id,'1','1',b'0',r.tenant_id FROM system_role r JOIN system_menu m ON m.id BETWEEN 920100 AND 920302
WHERE r.code='work_demo' AND r.deleted=0 AND r.tenant_id=1
AND NOT EXISTS (SELECT 1 FROM system_role_menu rm WHERE rm.role_id=r.id AND rm.menu_id=m.id AND rm.deleted=0);
