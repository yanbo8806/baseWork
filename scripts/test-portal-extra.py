import json,copy,uuid,urllib.request,urllib.error
from composition_api import client
from work_api import ROOT,Api
admin,suffix=client();state=json.loads((ROOT/('.runtime/appliance/portal-demo'+suffix+'.json')).read_text('utf8'));accounts=json.loads((ROOT/('.runtime/appliance/portal-accounts'+suffix+'.json')).read_text('utf8'));checks=[]
def check(n,ok):assert ok,n;checks.append(n);print('PASS',n,flush=True)
def login(k):
 a=Api.__new__(Api);a.base=admin.base;a.headers={'Content-Type':'application/json','tenant-id':admin.headers['tenant-id']};r=a('/system/auth/login',{v:accounts[k][v] for v in ['username','password']});a.user=r['userId'];a.headers['Authorization']='Bearer '+r['accessToken'];return a
employee=login('employee');manager=login('data');form='/work/portal/apps/'+state['collection'];entry='/work/portal/apps/'+state['business'];original=admin(form+'/management')
def config(path,e,grants,mode=None):return admin(path,{'revision':e['revision'],'name':e['name'],'description':e['description'],'accessMode':mode or e['access_mode'],'grants':grants},'PUT')
def public(path,data=None):
 req=urllib.request.Request(admin.base+'/work/forms-public/'+path,headers={'Content-Type':'application/json'},data=None if data is None else json.dumps(data).encode())
 try:return json.load(urllib.request.urlopen(req))
 except urllib.error.HTTPError as e:return json.load(e)
try:
 e=config(form,original,original['grants'],'ANONYMOUS');token=e['anonymousUrl'].split('/')[-1];check('Explicit anonymous mode exposes a separate public link',public(token)['code']==0)
 e=config(form,e,original['grants'],'INTERNAL');check('Switching back to internal closes anonymous endpoint',public(token)['code']==403)
 page=employee(form+'/form');nonce=page['nonce'];boundary='work'+uuid.uuid4().hex;body=('--'+boundary+'\r\nContent-Disposition: form-data; name="nonce"\r\n\r\n'+nonce+'\r\n--'+boundary+'\r\nContent-Disposition: form-data; name="file"; filename="evidence.md"\r\nContent-Type: text/plain\r\n\r\n虚构培训证明，用于附件权限演示。\r\n--'+boundary+'--\r\n').encode()
 req=urllib.request.Request(employee.base+form+'/attachments',headers={**employee.headers,'Content-Type':'multipart/form-data; boundary='+boundary},data=body);file=json.load(urllib.request.urlopen(req));check('Authenticated attachments upload with bound form nonce',file['code']==0)
 payload={'version':page['version'],'nonce':nonce,'requestKey':uuid.uuid4().hex,'answers':{'name':'附件演示','course':'business','budget':0,'reason':'虚构材料'},'attachments':[file['data']['id']]};receipt=employee(form+'/form',payload)['receipt'];task=next(t for t in manager('/work/portal/inbox')['forms'] if t['id']==receipt);manager('/work/portal/inbox/FORM/'+task['taskId'],{'approve':False,'reason':'演示补证退回'});check('Rejected form result reaches applicant',next(r for r in employee('/work/portal/requests') if r['resource_id']==receipt)['state']=='REJECTED')
finally:config(form,admin(form+'/management'),original['grants'],original['access_mode'])
original=admin(entry+'/management');business='/work/workspace/apps/'+state['app'];other=admin(business+'/entities/requests/rows',{'name':'管理员只读示例','category':'办公服务','amount':80,'date':'2026-11-26','description':'用于验证只读全量与本人写权限不交叉'})
try:
 grants=copy.deepcopy(original['grants']);grants.append({'subjectType':'USER','subjectId':employee.user,'canUse':False,'canDesign':False,'canData':True,'canPublish':False,'useMode':'READ','dataScope':'ALL'});e=config(entry,original,grants)
 check('Read-all grant exposes administrator row for viewing',any(r['id']==other['id'] for r in employee(business+'/entities/requests/rows')['items']))
 check('Own-write plus read-all cannot edit another owner',employee(business+'/entities/requests/rows/'+other['id'],{**other,'description':'不得写入'},'PUT',raw=True)['code']==403)
 grants=[g for g in original['grants'] if not(g['subjectType']=='ROLE' and g['subjectId']==accounts['employee']['roleId'])];grants.append({'subjectType':'DEPT','subjectId':accounts['employee']['deptId'],'canUse':True,'canDesign':False,'canData':False,'canPublish':False,'useMode':'READ','dataScope':'OWN'});config(entry,e,grants);check('Department membership grants entry use',employee(entry)['rights']['use']);check('Department read-only grant denies submission writes',employee(entry+'/entities/requests/rows',{'name':'blocked'},raw=True)['code']==403)
finally:config(entry,admin(entry+'/management'),original['grants']);admin(business+'/entities/requests/rows/'+other['id']+'?revision='+str(other['revision']),method='DELETE')
(ROOT/('.runtime/appliance/portal-extra'+suffix+'.json')).write_text(json.dumps({'checks':checks},ensure_ascii=False,indent=2),'utf8')
