from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];JAVA=ROOT/'app/yudao/yudao-server/src/main/java/cn/iocoder/yudao/server/work/appliance'
p=JAVA/'WorkPortalService.java';s=p.read_text('utf8').replace('SELECT * FROM work_portal_app WHERE tenant_id=? ORDER BY updated_at DESC','SELECT * FROM work_portal_app WHERE tenant_id=? AND state<>\'ARCHIVED\' ORDER BY updated_at DESC')
s=s.replace('long owner=s.scope.user();\n  if(kind.equals', 'long owner=s.scope.user();var existing=acl.resource(kind,resource);if(existing!=null){acl.require(existing.get("id").toString(),"publish");return detail(existing.get("id").toString());}\n  if(kind.equals')
p.write_text(s,'utf8')
p=JAVA/'WorkPortalAccess.java';s=p.read_text('utf8').replace('if(rows.isEmpty())throw new AccessDeniedException("应用不存在或未授权");return rows.get(0);','if(rows.isEmpty()||"ARCHIVED".equals(rows.get(0).get("state")))throw new AccessDeniedException("应用不存在或已归档");return rows.get(0);');p.write_text(s,'utf8')
p=ROOT/'scripts/clean-historical-workspace-demo.py';s=p.read_text('utf8').replace("'MCP授权边界测试'", "'MCP授权边界验收'").replace("'收集修订测试':'test-lowcode-api.py'", "'收集限额验收':'test-lowcode-gallery.py'")
s=s.replace("SET state='OFFLINE',revision", "SET state='ARCHIVED',revision").replace('old portal entries retained offline','old portal entries retained archived')
p.write_text(s,'utf8')
print('Archived demo entries retain grants; authorized publishers reuse existing entry')
