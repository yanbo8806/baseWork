"""Authorization and end-to-end business workflow regression using three real identities."""
import json,uuid,copy,urllib.request,urllib.error,sys
from work_api import Api,ROOT
from composition_api import client
admin,suffix=client();state=json.loads((ROOT/('.runtime/appliance/portal-demo'+suffix+'.json')).read_text('utf8'));accounts=json.loads((ROOT/('.runtime/appliance/portal-accounts'+suffix+'.json')).read_text('utf8'));checks=[]
def check(name,ok=True):assert ok,name;checks.append(name);print('PASS',name,flush=True)
def login(key):
 a=Api.__new__(Api);a.base=admin.base;a.headers={'Content-Type':'application/json','tenant-id':admin.headers['tenant-id']};v=a('/system/auth/login',{k:accounts[key][k] for k in ['username','password']});a.headers['Authorization']='Bearer '+v['accessToken'];a.user=v['userId'];return a
employee=login('employee');designer=login('designer');manager=login('data');entry='/work/portal/apps/'+state['business'];business='/work/workspace/apps/'+state['app'];form='/work/portal/apps/'+state['collection']
check('Employee sees published authorized applications',state['business'] in [a['id'] for a in employee('/work/portal/apps')]);check('Employee has no management applications',employee('/work/portal/apps?manage=true')==[])
check('Employee cannot edit schema',employee(business+'/model',{'revision':1,'definition':{}},'PUT',raw=True)['code']==403)
check('Employee cannot change grants',employee(entry,{},'PUT',raw=True)['code']==403)
check('Employee cannot read collection backend',employee(form+'/submissions',raw=True)['code']==403)
model=designer(business+'/model');check('Designer can edit without reading data',model['canDesign'] and not model['canRead'] and designer(business+'/entities/requests/rows',raw=True)['code']==403)
saved=designer(business+'/model',{'revision':model['revision'],'definition':model['definition']},'PUT');check('Designer saves draft successfully',saved['revision']>model['revision']);check('Designer cannot publish without publication grant',designer(business+'/model/publish',{'revision':saved['revision']},raw=True)['code']==403)
check('Data manager can read but cannot design',manager(business+'/entities/requests/rows')['total']>=0 and manager(business+'/model',{'revision':saved['revision'],'definition':saved['definition']},'PUT',raw=True)['code']==403)
row=employee(entry+'/entities/requests/rows',{'name':'权限链路验证 '+uuid.uuid4().hex[:6],'category':'培训费用','amount':260,'date':'2026-11-26','description':'虚构验收记录，验证员工申请到人工审批'})
check('Real employee owns saved business row',row['owner_id']==employee.user)
employee(entry+'/entities/requests/rows/'+row['id']+'/submit',{'revision':row['revision']})
tasks=manager('/work/portal/inbox')['business'];task=next(t for t in tasks if t['id']==row['id']);manager('/work/portal/inbox/BUSINESS/'+task['taskId'],{'approve':True,'reason':'演示验收通过'})
items=employee('/work/portal/requests');req=next(r for r in items if r['resource_id']==row['id']);check('Employee sees approved result',employee('/work/portal/requests/'+req['id'])['state']=='APPROVED')
check('Other user cannot read personal request',manager('/work/portal/requests/'+req['id'],raw=True)['code']==403)
page=employee(form+'/form');payload={'version':page['version'],'nonce':page['nonce'],'requestKey':uuid.uuid4().hex,'answers':{'name':'员工演示','course':'analysis','budget':300,'reason':'真实账号填写，数据仅作演示'}};receipt=employee(form+'/form',payload)['receipt'];check('Internal submission replay returns same own receipt',employee(form+'/form',payload)['receipt']==receipt)
original=admin(form+'/management');changed=copy.deepcopy(original['grants']);changed.append({'subjectType':'USER','subjectId':manager.user,'canUse':True,'canDesign':False,'canData':False,'canPublish':False,'useMode':'WRITE','dataScope':'OWN'})
# Use a separate identity grant only if no duplicate; the manager already has data rights.
for g in changed:
 if g['subjectType']=='USER' and g['subjectId']==manager.user:g['canUse']=True
changed=[g for i,g in enumerate(changed) if not any(x['subjectType']==g['subjectType'] and x['subjectId']==g['subjectId'] for x in changed[:i])]
def configure(e,grants,mode=None):return admin('/work/portal/apps/'+e['id'],{'revision':e['revision'],'name':e['name'],'description':e['description'],'accessMode':mode or e['access_mode'],'grants':grants},'PUT')
try:
 current=configure(original,changed);check('Cross-user form replay denied',manager(form+'/form',payload,raw=True)['code']==403)
finally:configure(admin(form+'/management'),original['grants'])
tasks=manager('/work/portal/inbox')['forms'];task=next(t for t in tasks if t['id']==receipt);manager('/work/portal/inbox/FORM/'+task['taskId'],{'approve':True,'reason':'资料已核对，演示通过'})
req=next(r for r in employee('/work/portal/requests') if r['resource_id']==receipt);check('Internal form result follows native BPM',employee('/work/portal/requests/'+req['id'])['state']=='APPROVED')
public=admin('/work/forms/apps/'+state['form'])['publicPath'].split('/')[-1]
request=urllib.request.Request(admin.base+'/work/forms-public/'+public)
try:r=json.load(urllib.request.urlopen(request))
except urllib.error.HTTPError as ex:r=json.load(ex)
check('Internal form denies anonymous URL',r['code']!=0)
e=admin(entry+'/management');original=copy.deepcopy(e)
try:
 current=configure(e,[g for g in e['grants'] if not(g['subjectType']=='ROLE' and g['subjectId']==accounts['employee']['roleId'])]);check('Revoked employee cannot use saved URL',employee(entry,raw=True)['code']==403);check('Revocation blocks direct business API',employee(business+'/entities/requests/rows',raw=True)['code']==403)
 current=configure(current,original['grants']+[{'subjectType':'USER','subjectId':employee.user,'canUse':False,'canDesign':False,'canData':True,'canPublish':False,'useMode':'READ','dataScope':'OWN'}]);check('Read-only data grant cannot override a separate valid write grant',employee(entry)['rights']['write'])
finally:configure(admin(entry+'/management'),original['grants'])
check('Inactive entry rejects new use',bool(admin(entry+'/unpublish',{})));check('Unpublished entry cannot be opened',employee(entry,raw=True)['code']==403);e=admin(entry+'/management');admin(entry+'/publish',{'revision':e['revision']})
(ROOT/('.runtime/appliance/portal-live-evidence'+suffix+'.json')).write_text(json.dumps({'checks':checks,'businessRow':row['id'],'formSubmission':receipt},ensure_ascii=False,indent=2),'utf8')
print('Completed',len(checks),'live checks',suffix or 'platform')
