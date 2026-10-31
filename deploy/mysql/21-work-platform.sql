-- Work demo environment customizations; run once on this project's isolated database.
SET NAMES utf8mb4;
UPDATE system_tenant SET name='Work演示企业', contact_name='演示管理员', contact_mobile='', websites='localhost:8080,127.0.0.1:8080', expire_time='2099-12-31 23:59:59' WHERE id=1;
UPDATE system_users SET nickname='演示管理员', email='admin@example.invalid', mobile='', avatar='', remark='Work演示环境管理员' WHERE id=1;
UPDATE system_users SET email='', mobile='', avatar='' WHERE tenant_id=1 AND id<>1;
UPDATE system_dept SET name='Work演示企业' WHERE id=100;
UPDATE system_dept SET name='运营中心' WHERE id=101;
UPDATE system_dept SET name='业务中心' WHERE id=102;
UPDATE system_dept SET name='平台研发部' WHERE id=103;
UPDATE system_menu SET visible=b'0' WHERE parent_id=0 AND id NOT IN (1,2,148,480,597);
UPDATE system_menu SET visible=b'0' WHERE id IN (735,736);
UPDATE system_menu SET name='客户经营', sort=1, icon='ep:user-filled' WHERE id=480;
UPDATE system_menu SET name='订单与产品', sort=2, icon='ep:goods-filled' WHERE id=597;
UPDATE system_menu SET name='流程协同', sort=3 WHERE id=148;
UPDATE system_menu SET sort=80 WHERE id=1;
UPDATE system_menu SET sort=90 WHERE id=2;
INSERT INTO system_menu (id,name,permission,type,sort,parent_id,path,icon,component,component_name,status,visible,keep_alive,always_show,creator,updater,deleted)
VALUES (910001,'品牌管理','',2,1,1,'work-brand','ep:brush','work/brand/index','WorkBrand',0,b'1',b'1',b'1','1','1',b'0')
ON DUPLICATE KEY UPDATE id=id;
INSERT INTO system_menu (id,name,permission,type,sort,parent_id,path,icon,component,component_name,status,visible,keep_alive,always_show,creator,updater,deleted)
VALUES (910002,'商机转订单','work:sales:convert',3,99,493,'','','','',0,b'1',b'1',b'1','1','1',b'0')
ON DUPLICATE KEY UPDATE id=id;
INSERT INTO system_menu (id,name,permission,type,sort,parent_id,path,icon,component,component_name,status,visible,keep_alive,always_show,creator,updater,deleted)
VALUES (910003,'经营工作台','work:dashboard:query',3,99,480,'','','','',0,b'1',b'1',b'1','1','1',b'0')
ON DUPLICATE KEY UPDATE id=id;
