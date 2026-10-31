"""Own navigation records; native screens/controllers stay in the upstream modules."""
from pathlib import Path
import re
from work_api import ROOT,quote

menus = [
 (930000,'智能工作中心','',1,4,0,'/ai1','ep:magic-stick','',''),
 (930010,'资源总览','ai1:home:query',2,1,930000,'home','ep:data-analysis','ai1/home/index','Ai1Home'),
 (930020,'数字员工与专家','ai1:agent:query',2,2,930000,'agent','ep:avatar','ai1/agent/index','Ai1Agent'),
 (930030,'专家会话','',2,3,930000,'session','ep:chat-dot-round','ai1/session/index','Ai1Session'),
 (930040,'知识库','ai1:knowledge:query',2,4,930000,'knowledge','ep:collection','ai1/knowledge/index','Ai1Knowledge'),
 (930050,'技能库','ai1:skill:query',2,5,930000,'skill','ep:reading','ai1/skill/index','Ai1Skill'),
 (930060,'长期记忆','ai1:memory:query',2,6,930000,'memory','ep:notebook','ai1/memory/index','Ai1Memory'),
 (930070,'模型与供应商','ai1:provider:query',2,7,930000,'provider','ep:cpu','ai1/model/provider/index','Ai1Provider'),
 (930080,'MCP 工具','ai1:mcp:query',2,8,930000,'mcp','ep:connection','ai1/mcp/index','Ai1Mcp'),
 (930090,'会话管理','ai1:session:query',2,9,930000,'conversation/session','ep:chat-line-square','ai1/agent/session/index','Ai1AgentSessionList'),
 (930100,'经营报告','work:ai:query',2,10,930000,'/work-ai-reports','ep:document','work/ai/reports','WorkAiReports'),
 (931010,'演示场景','work:iot:query',2,0,860,'/work-iot-demo','ep:video-play','work/iot/demo','WorkIotDemo'),
]
columns='id,name,permission,type,sort,parent_id,path,icon,component,component_name,status,visible,keep_alive,always_show,creator,updater,deleted'
output=['-- Work-authored navigation; reuse the native modules and their permission contracts.','SET NAMES utf8mb4;',
        "UPDATE system_menu SET name='物联运营中心',visible=1,sort=5 WHERE id=860;",
        "UPDATE system_menu SET name='AI 智能中心',sort=3 WHERE id=920100;",
        "UPDATE system_menu SET name='IoT 设备中心',sort=4 WHERE id=920200;"]
for row in menus:
    output.append('INSERT INTO system_menu ('+columns+') VALUES ('+','.join(quote(v) for v in (*row,0,True,True,True,'1','1',False))+') ON DUPLICATE KEY UPDATE id=id;')

parents={'home':930010,'agent':930020,'knowledge':930040,'knowledge-document':930040,'skill':930050,
         'memory':930060,'provider':930070,'model':930070,'mcp':930080,'session':930090,'session-message':930090}
sources=ROOT/'app/yudao/yudao-module-ai1-springai/src/main/java'
permissions=set()
for path in sources.rglob('*Controller.java'):
    permissions.update(re.findall(r"hasPermission\('(ai1:[^']+)'\)",path.read_text('utf8')))
for idx,permission in enumerate(sorted(permissions),930200):
    parent=parents.get(permission.split(':')[1],930000)
    row=(idx,permission,permission,3,1,parent,'','','','',0,True,True,True,'1','1',False)
    output.append('INSERT INTO system_menu ('+columns+') VALUES ('+','.join(quote(v) for v in row)+') ON DUPLICATE KEY UPDATE id=id;')

# Scope changes only to the explicit demo role. Configuration writes remain administrator-only.
output.append("""INSERT INTO system_role_menu (role_id,menu_id,creator,updater,deleted,tenant_id)
SELECT r.id,m.id,'1','1',0,r.tenant_id FROM system_role r JOIN system_menu m
ON ((m.id BETWEEN 930000 AND 930999 AND (m.type<>3 OR m.permission LIKE '%:query' OR m.permission='ai1:knowledge:search'))
 OR (m.id BETWEEN 860 AND 979 AND (m.type<>3 OR m.permission LIKE '%:query' OR m.permission IN ('iot:device:debug','iot:alert-record:update')))
 OR m.id=931010)
WHERE r.code='work_demo' AND r.tenant_id=1 AND r.deleted=0 AND m.deleted=0
AND m.id NOT IN (930060,930070,930080,930090)
AND m.permission NOT IN ('ai1:memory:query','ai1:provider:query','ai1:model:query','ai1:mcp:query','ai1:session:query','ai1:session-message:query')
AND NOT EXISTS (SELECT 1 FROM system_role_menu rm WHERE rm.role_id=r.id AND rm.menu_id=m.id AND rm.deleted=0);""")
(ROOT/'deploy/mysql/42-native-menus.sql').write_text('\n'.join(output)+'\n','utf8',newline='\n')
print('Native menu and permission migration generated')
