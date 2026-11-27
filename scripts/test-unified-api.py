"""Exercise unified data access with real accounts; only register reusable local sources."""
import json
from work_api import Api,ROOT
from composition_api import client
admin,suffix=client()
demo=json.loads((ROOT/('.runtime/appliance/composition-demo'+suffix+'.json')).read_text('utf8'))
portal=json.loads((ROOT/('.runtime/appliance/portal-demo'+suffix+'.json')).read_text('utf8'))
accounts=json.loads((ROOT/('.runtime/appliance/portal-accounts'+suffix+'.json')).read_text('utf8'))
checks=[]
def check(name,ok):
 assert ok,name
 checks.append(name);print('PASS',name,flush=True)
def login(role):
 a=Api.__new__(Api);a.base=admin.base;a.headers={'Content-Type':'application/json','tenant-id':admin.headers['tenant-id']}
 v=a('/system/auth/login',{k:accounts[role][k] for k in ['username','password']});a.headers['Authorization']='Bearer '+v['accessToken'];a.user=v['userId'];return a
base='/work/workspace/apps/'+demo['appId']
a=admin(base+'/sources/entity/employees',{})
b=admin(base+'/sources/entity/employees',{})
check('Local table registration reuses the same source',a['id']==b['id']==demo['employeeSourceId'])
r=admin(base+'/sources/'+a['id']+'/records?page=1&search=EMP001')
check('Record picker searches authorized business records',r['total']>0 and all('EMP001' in json.dumps(i) for i in r['items']))
check('Record picker returns Chinese field labels',any(c['label']!=c['key'] for c in r['columns']))
check('Invalid picker pagination rejected',admin(base+'/sources/'+a['id']+'/records?page=0',raw=True)['code']!=0)
data=admin(base+'/datasets/'+demo['datasetId']+'/query')
check('Dataset shares the exact local business source',data['sourceId']==a['id'] and data['total']>=1)
employee,designer,manager=login('employee'),login('designer'),login('data')
bp='/work/workspace/apps/'+portal['app'];source=admin(bp+'/sources/entity/requests',{})['id']
check('Employee cannot register data connections',employee(bp+'/sources/entity/requests',{},raw=True)['code']==403)
check('Data manager cannot register data connections',manager(bp+'/sources/entity/requests',{},raw=True)['code']==403)
check('Design-only grant cannot read source rows',designer(bp+'/sources/'+source+'/records',raw=True)['code']==403)
check('Employee runtime does not expose development source APIs',employee(bp+'/sources/'+source+'/records',raw=True)['code']==403)
rows=employee('/work/portal/apps/'+portal['business']+'/entities/requests/rows')['items']
check('Employee runtime retains owner scope',len(rows)>0 and all(i['owner_id']==employee.user for i in rows))
check('Data manager sees the authorized data scope',manager(bp+'/sources/'+source+'/records')['total']>=len(rows))
check('No access to another business through source picker',employee(base+'/sources/'+a['id']+'/records',raw=True)['code']==403)
cap=next(x for x in manager('/work/workspace/bootstrap')['apps'] if x['id']==portal['app'])
check('Workspace exposes explicit independent capabilities',cap['canRead'] and not cap['canDesign'])
inbox=admin('/work/portal/inbox')
check('Unified inbox includes native business, forms and flows',set(inbox)=={'business','composition','forms'})
runs=admin(base+'/flow-runs');finished=[r for r in runs if r['state']=='COMPLETED']
if finished:
 full=admin(base+'/flow-runs/'+finished[0]['id'])
 if full['result'].get('ai'):
  ai=admin('/work/ai-studio/runs/'+full['result']['ai']['id'])
  check('Historical AI result retains its original business and check',ai['context']['appId']==demo['appId'] and ai['context'].get('checkId')==full['result']['check']['id'])
old=next((x for x in admin(base+'/members') if x['userId']==manager.user),None)
try:
 admin(base+'/members/'+str(manager.user),{'role':'VIEWER','rowScope':'OWN'},'PUT')
 own=manager(base+'/sources/'+a['id']+'/records')
 check('Source picker enforces own-record filtering',all(r['_owner']==manager.user for r in own['items']))
 admin(base+'/members/'+str(manager.user),{'role':'VIEWER','rowScope':'ALL'},'PUT')
 check('Source picker reflects explicit all-record grant',manager(base+'/sources/'+a['id']+'/records')['total']==data['total'])
 admin(base+'/members/'+str(manager.user),{'role':'REMOVE','rowScope':'ALL'},'PUT')
 check('Revocation blocks a bookmarked source picker',manager(base+'/sources/'+a['id']+'/records',raw=True)['code']==403)
finally:
 admin(base+'/members/'+str(manager.user),{'role':old['role'] if old else 'REMOVE','rowScope':old['rowScope'] if old else 'ALL'},'PUT')
(ROOT/('.runtime/appliance/unified-api'+suffix+'.json')).write_text(json.dumps({'checks':checks},ensure_ascii=False,indent=2),'utf8')
print('Completed',len(checks),'unified API checks',suffix or 'platform')
