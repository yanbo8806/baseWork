SET NAMES utf8mb4;
INSERT INTO system_menu (id,name,permission,type,sort,parent_id,path,icon,component,component_name,status,visible,keep_alive,always_show,creator,updater,deleted) VALUES
(932030,'图片与资料整理','work:ocr:query',2,8,930000,'ocr','ep:document-copy','work/ai/ocr','WorkOcrExpert',0,1,1,1,'1','1',0),
(932031,'提交OCR识别','work:ocr:run',3,1,932030,'','','','',0,1,1,1,'1','1',0)
ON DUPLICATE KEY UPDATE id=id;
