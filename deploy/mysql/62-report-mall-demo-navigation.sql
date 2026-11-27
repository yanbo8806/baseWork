SET NAMES utf8mb4;
-- New local demo pages; the optional licensed Jimu plugin remains disabled.
INSERT INTO system_menu (id,name,permission,type,sort,parent_id,path,icon,component,component_name,status,visible,keep_alive,always_show)
VALUES
 (970100,'经营明细报表','',2,1,207,'center','ep:document','report/center/index','WorkReportCenter',0,b'1',b'1',b'1'),
 (970101,'大屏模板','',2,3,207,'templates','ep:collection','report/templates/index','WorkReportTemplates',0,b'1',b'1',b'1'),
 (970102,'大屏示例','',2,4,207,'examples','ep:monitor','report/examples/index','WorkReportExamples',0,b'1',b'1',b'1'),
 (970103,'消费者商城','',2,1,449,'demo','ep:cellphone','mall/demo/index','WorkMallDemo',0,b'1',b'1',b'1');
UPDATE system_menu SET name='大屏设计与项目',sort=2 WHERE id=341;
