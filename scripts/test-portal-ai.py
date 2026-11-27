import json,uuid,time,sys,hashlib,re,urllib.request,urllib.parse,urllib.error
from work_api import ROOT,Api
from composition_api import client
admin,suffix=client();state=json.loads((ROOT/('.runtime/appliance/portal-demo'+suffix+'.json')).read_text('utf8'));accounts=json.loads((ROOT/('.runtime/appliance/portal-accounts'+suffix+'.json')).read_text('utf8'));checks=[]
def login(name):
 a=Api.__new__(Api);a.base=admin.base;a.headers={'Content-Type':'application/json','tenant-id':admin.headers['tenant-id']};r=a('/system/auth/login',{k:accounts[name][k] for k in ['username','password']});a.user=r['userId'];a.headers['Authorization']='Bearer '+r['accessToken'];return a
def check(name,ok):assert ok,name;checks.append(name);print('PASS',name,flush=True)
employee=login('employee');designer=login('designer');origin='http://localhost:'+('8196' if suffix else '8080');engine='http://localhost:'+('8197' if suffix else '8189')
def native(path,token=None,data=None,form=False):
 headers={} if token is None else {'Authorization':'Bearer '+token}
 if form:headers.update({'Origin':origin,'Content-Type':'application/x-www-form-urlencoded'});body=urllib.parse.urlencode(data).encode()
 else:body=None if data is None else json.dumps(data).encode();headers['Content-Type']='application/json'
 try:r=urllib.request.urlopen(urllib.request.Request(engine+path,headers=headers,data=body),timeout=40)
 except urllib.error.HTTPError as e:r=e
 text=r.read().decode();return r.status,text
verifier=uuid.uuid4().hex+uuid.uuid4().hex;grant=designer('/work/ai-studio/designer-session',{'challenge':hashlib.sha256(verifier.encode()).hexdigest(),'origin':origin});status,body=native('/work-sso/consume',data={'code':grant['code'],'verifier':verifier},form=True);check('Designer SSO works without second password',status==200);token=json.loads(re.search(r'work-sso-token",("[^"]+")',body).group(1))
status,body=native('/admin/api/user/profile',token);profile=json.loads(body)['data'];check('Normal designer is not workspace administrator',profile['role']==['USER','USER:/WORKSPACE/default'])
nativeId=admin('/work/portal/apps/'+state['knowledge']+'/management')['resource_id'];status,body=native('/admin/api/workspace/default/application/'+nativeId,token);check('Designer cannot open another author application',status in (401,403) or json.loads(body).get('code') not in (0,200))
status,body=native('/chat/api/open');check('Integrated native public chat cannot bypass Work grants',status==403)
entry='/work/portal/apps/'+state['knowledge'];k=uuid.uuid4().hex;r=employee(entry+'/ai-runs',{'requestKey':k,'message':'出差报销需要什么材料？简要说明。'});check('AI enqueue idempotency',employee(entry+'/ai-runs',{'requestKey':k,'message':'出差报销需要什么材料？简要说明。'})['id']==r['id']);state['knowledgeRun']=r['id']
r=employee('/work/portal/apps/'+state['businessAi']+'/ai-runs',{'requestKey':uuid.uuid4().hex,'message':'说明我当前申请记录的状态，简要列出下一步办理建议。只使用工具返回的本人记录。'});state['businessRun']=r['id']
(ROOT/('.runtime/appliance/portal-ai-test'+suffix+'.json')).write_text(json.dumps({'checks':checks,'runs':[state['knowledgeRun'],state['businessRun']]},ensure_ascii=False,indent=2),'utf8')
print('Queued real native AI validation; poll persisted task IDs',flush=True)
