"""Read-only inventory; every removal must later reference this reviewed manifest."""
import json,re,subprocess
from work_api import ROOT,sql
from composition_api import client
api,suffix=client();tenant=int(api.headers['tenant-id'])
def query(s):
 if not suffix:return sql(s)
 return subprocess.check_output(['docker','exec','-i','work-private-97ee9f182f94-mysql-1','sh','-c','MYSQL_PWD="$MYSQL_ROOT_PASSWORD" exec mysql --default-character-set=utf8mb4 -N -B -uroot "$MYSQL_DATABASE"'],input=s.encode()).decode('utf8')
ids={}
for f in (ROOT/'.runtime/appliance').glob('*.json'):
 if any(t in f.name for t in ['reset','inventory','new-business','canvas']):continue
 if bool('-standalone' in f.stem)!=bool(suffix):continue
 for v in set(re.findall(r'[a-f0-9]{8}(?:-[a-f0-9]{4}){3}-[a-f0-9]{12}',f.read_text('utf8',errors='replace'))):ids.setdefault(v,[]).append(f.name)
out={'tenant':tenant,'edition':suffix or 'platform','apps':[],'forms':[]}
for table,key in [('work_workspace_app','apps'),('work_form_app','forms')]:
 rows=query('SELECT id,name,owner_id FROM '+table+' WHERE tenant_id='+str(tenant)+' ORDER BY created_at;')
 for line in rows.splitlines():
  id,name,owner=line.split('\t');proof=ids.get(id,[]);out[key].append({'id':id,'name':name,'owner':int(owner),'evidence':proof})
for key,t in [('reportCount','work_workspace_report'),('checkCount','work_workspace_check'),('flowRunCount','work_workspace_flow_run'),('portalCount','work_portal_app')]:out[key]=int(query('SELECT COUNT(*) FROM '+t+' WHERE tenant_id='+str(tenant)))
(ROOT/('.runtime/appliance/reset-inventory'+suffix+'.json')).write_text(json.dumps(out,ensure_ascii=False,indent=2),'utf8')
print(json.dumps(out,ensure_ascii=False,indent=2))
