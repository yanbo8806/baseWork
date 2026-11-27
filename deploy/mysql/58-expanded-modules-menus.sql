SET NAMES utf8mb4;
-- Existing native module screens become available to the platform; tenant packages remain unchanged.
UPDATE system_menu SET visible=1 WHERE id IN (114,207,272,373,449,791,959,1348,1418,1476,1894,8000,8200) AND deleted=0;
UPDATE system_menu SET name='OA 办公',sort=10 WHERE id=8200;
UPDATE system_menu SET name='PMS 项目管理',sort=11 WHERE id=8000;
UPDATE system_menu SET name='HRM 人事',sort=12 WHERE id=1476;
UPDATE system_menu SET name='FMS 财务',sort=13 WHERE id=1894;
UPDATE system_menu SET name='WMS 仓储',sort=14 WHERE id=1348;
UPDATE system_menu SET name='MES 制造',sort=15 WHERE id=959;
UPDATE system_menu SET name='商城',sort=16 WHERE id=449;
UPDATE system_menu SET name='会员中心',sort=17 WHERE id=373;
UPDATE system_menu SET name='支付管理',sort=18 WHERE id=114;
UPDATE system_menu SET name='报表与大屏',sort=6 WHERE id=207;
UPDATE system_menu SET name='AI 工作流与创作',sort=7 WHERE id=791;
UPDATE system_menu SET name='公众号',sort=19 WHERE id=272;
UPDATE system_menu SET name='IM 即时通讯',sort=20 WHERE id=1418;
UPDATE system_menu SET path='home' WHERE id=1347 AND path='mes/home/index';
INSERT INTO system_menu (id,name,permission,type,sort,parent_id,path,icon,component,component_name,status,visible,keep_alive,always_show,creator,updater,deleted)
VALUES (933000,'基座能力','system:tenant-package:query',2,0,1,'capabilities','ep:grid','work/modules/index','WorkModuleCenter',0,1,1,1,'1','1',0)
ON DUPLICATE KEY UPDATE id=id;
