"""Remove explicitly identified historical demo resources after recoverable backups.
Does not delete accounts, grants, model configurations, knowledge or unrecognized resources.
"""
import json,subprocess,re,datetime,sys
from work_api import ROOT,sql,quote
from composition_api import client
api,suffix=client();tenant=int(api.headers['tenant-id']);inv=json.loads((ROOT/('.runtime/appliance/reset-inventory'+suffix+'.json')).read_text('utf8'))
def query(s):
 if not suffix:return sql(s)
 return subprocess.check_output(['docker','exec','-i','work-private-97ee9f182f94-mysql-1','sh','-c','MYSQL_PWD="$MYSQL_ROOT_PASSWORD" exec mysql --default-character-set=utf8mb4 -N -B -uroot "$MYSQL_DATABASE"'],input=s.encode()).decode('utf8')
proof={}
roots=[ROOT/'.runtime/appliance',ROOT/'.runtime']
for folder in roots:
 for f in folder.glob('*.json'):
  if any(x in f.name for x in ['canvas','inventory','reset','cleanup']):continue
  if suffix and folder==ROOT/'.runtime':continue
  if suffix and not any(x in f.stem for x in ['standalone','independent']):continue
  if not suffix and any(x in f.stem for x in ['standalone','independent']):continue
  content=f.read_text('utf8',errors='replace')
  for id in set(re.findall(r'[a-f0-9]{8}(?:-[a-f0-9]{4}){3}-[a-f0-9]{12}',content)):proof.setdefault(id,[]).append(str(f.relative_to(ROOT)))
apps=[a['id'] for a in inv['apps'] if proof.get(a['id'])]
forms=[a['id'] for a in inv['forms'] if proof.get(a['id'])]
# A recorded public URL is also exact resource evidence.
if not suffix:
 text=(ROOT/'.runtime/lowcode-ui-verification.json').read_text('utf8');token=json.loads(text)['publicUrl'].split('/')[-1]
 for id in query('SELECT id FROM work_form_app WHERE tenant_id=1 AND public_key='+quote(token)).splitlines():forms.append(id);proof[id]=['.runtime/lowcode-ui-verification.json:publicUrl']
 # Exact historical test names are tied to their scripts, not a broad LIKE rule.
 names={'用户自建问卷 · UI验收':'test-lowcode-ui.cjs','MCP授权边界验收':'test-form-mcp.py','收集限额验收':'test-lowcode-gallery.py'}
 for a in inv['forms']:
  if a['name'] in names and a['id'] not in forms:forms.append(a['id']);proof[a['id']]=['scripts/'+names[a['name']]]
apps=list(dict.fromkeys(apps));forms=list(dict.fromkeys(forms));allids=apps+forms
assert all(re.fullmatch('[a-f0-9-]{36}',x) for x in allids)
def ins(values):return '('+','.join(quote(x) for x in values)+')' if values else "('')"
A,F=ins(apps),ins(forms);condition='tenant_id='+str(tenant)
portal=query("SELECT id FROM work_portal_app WHERE "+condition+" AND ((kind='BUSINESS' AND resource_id IN "+A+") OR (kind='FORM' AND resource_id IN "+F+") OR (kind='AI' AND JSON_UNQUOTE(JSON_EXTRACT(binding_json,'$.businessAppId')) IN "+A+"))").splitlines();P=ins(portal)
checks={'apps':apps,'forms':forms,'portalEntries':portal,'preservedApps':[a for a in inv['apps'] if a['id'] not in apps],'preservedForms':[a for a in inv['forms'] if a['id'] not in forms],'proof':{id:proof[id] for id in allids}}
out=ROOT/('.runtime/appliance/historical-cleanup'+suffix+'.json')
if '--apply' not in sys.argv:
 out.write_text(json.dumps(checks,ensure_ascii=False,indent=2),'utf8');print(json.dumps({k:len(v) for k,v in checks.items() if isinstance(v,list)},ensure_ascii=False));sys.exit()
if suffix:backup=json.loads((ROOT/'.runtime/appliance/canvas-backup-standalone.json').read_text('utf8'))['path'];assert (__import__('pathlib').Path(backup)/'database.sql').stat().st_size>100
else:backup=ROOT/'.runtime/appliance/backups/20261126-095017';assert (backup/'work.sql').stat().st_size>100
# Cancel only native processes owned by the selected demo records, through supported BPM API.
processes=query("SELECT DISTINCT process_id FROM work_workspace_row WHERE "+condition+" AND app_id IN "+A+" AND process_id IS NOT NULL UNION SELECT process_instance_id FROM work_form_submission WHERE "+condition+" AND app_id IN "+F+" AND process_instance_id IS NOT NULL UNION SELECT JSON_UNQUOTE(JSON_EXTRACT(result_json,'$.approval.processId')) FROM work_workspace_flow_run WHERE "+condition+" AND app_id IN "+A+" AND JSON_EXTRACT(result_json,'$.approval.processId') IS NOT NULL").splitlines()
cancelled=[]
for pid in processes:
 active=int(query('SELECT COUNT(*) FROM ACT_RU_EXECUTION WHERE PROC_INST_ID_='+quote(pid)))
 if active:
  response=api('/bpm/process-instance/cancel-by-admin',{'id':pid,'reason':'清理已备份的历史演示与验收业务，按用户确认执行'},'DELETE',raw=True)
  if response['code']!=0:raise RuntimeError('Demo BPM cancellation failed: '+str(response['code']))
  cancelled.append(pid)
active=int(query("SELECT COUNT(*) FROM work_workspace_report WHERE "+condition+" AND source_id IN "+ins(allids)+" AND status IN ('QUEUED','RUNNING')"))
assert active==0,'Wait for active historical report jobs'
commands=["START TRANSACTION", "UPDATE work_workspace_flow SET enabled=0 WHERE "+condition+" AND app_id IN "+A,
 "DELETE FROM work_workspace_flow_event WHERE "+condition+" AND run_id IN (SELECT id FROM work_workspace_flow_run WHERE "+condition+" AND app_id IN "+A+")",
 "DELETE FROM work_workspace_flow_run WHERE "+condition+" AND app_id IN "+A,
 "DELETE FROM work_ai_studio_run WHERE "+condition+" AND id IN (SELECT run_id FROM work_ai_studio_context WHERE "+condition+" AND app_id IN "+A+")",
 "DELETE FROM work_ai_studio_context WHERE "+condition+" AND app_id IN "+A,
 "DELETE FROM work_workspace_report_review WHERE "+condition+" AND report_id IN (SELECT id FROM work_workspace_report WHERE "+condition+" AND source_id IN "+ins(allids)+")",
 "DELETE FROM work_workspace_report WHERE "+condition+" AND source_id IN "+ins(allids),
 "DELETE FROM work_portal_ai_run WHERE "+condition+" AND entry_id IN "+P,
 "DELETE FROM work_portal_request WHERE "+condition+" AND entry_id IN "+P,
 "UPDATE work_portal_app SET state='ARCHIVED',revision=revision+1 WHERE "+condition+" AND id IN "+P]
for table in ['work_workspace_data_link']:
 commands.append('DELETE FROM '+table+' WHERE '+condition+' AND (target_app_id IN '+A+' OR source_id IN (SELECT id FROM work_workspace_source WHERE '+condition+' AND app_id IN '+A+'))')
for table in ['work_workspace_link','work_workspace_row','work_workspace_record','work_workspace_document','work_workspace_check','work_workspace_dataset','work_workspace_source','work_workspace_flow','work_workspace_release','work_workspace_model','work_workspace_audit']:
 commands.append('DELETE FROM '+table+' WHERE '+condition+' AND app_id IN '+A)
for table in ['work_form_activity','work_form_progress','work_form_attachment']:
 commands.append('DELETE FROM '+table+' WHERE '+condition+' AND app_id IN '+F)
commands.extend(['DELETE FROM work_form_submitter WHERE '+condition+' AND form_id IN '+F,'DELETE FROM work_form_submission WHERE '+condition+' AND app_id IN '+F,'DELETE FROM work_form_app WHERE '+condition+' AND id IN '+F,'DELETE FROM work_workspace_app WHERE '+condition+' AND id IN '+A,'COMMIT'])
# Permissions remain in their original grant/member records; archived portal metadata is retained offline.
query(';\n'.join(commands)+';')
checks.update(appliedAt=datetime.datetime.now().isoformat(),backup=str(backup),cancelledProcesses=cancelled,preserved='Accounts, grants, knowledge and unrecognized resources retained; old portal entries retained archived')
out.write_text(json.dumps(checks,ensure_ascii=False,indent=2),'utf8');print('Removed proven historical demo resources',len(apps),'businesses',len(forms),'forms; retained permissions')
