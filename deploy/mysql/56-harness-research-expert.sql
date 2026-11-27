SET NAMES utf8mb4;
INSERT INTO system_menu (id,name,permission,type,sort,parent_id,path,icon,component,component_name,status,visible,keep_alive,always_show,creator,updater,deleted) VALUES
(932020,'研发协作专家','work:harness:query',2,7,930000,'research','ep:cpu','work/ai/research','WorkHarnessExpert',0,1,1,1,'1','1',0),
(932021,'提交研发演示','work:harness:run',3,1,932020,'','','','',0,1,1,1,'1','1',0)
ON DUPLICATE KEY UPDATE id=id;
