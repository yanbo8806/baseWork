"""Prove a newly authored native application appears without adding a hardcoded Work code."""
import json,uuid,urllib.request,urllib.error,urllib.parse,hashlib,re
from work_api import ROOT,Api
from composition_api import client
admin,suffix=client();accounts=json.loads((ROOT/('.runtime/appliance/portal-accounts'+suffix+'.json')).read_text('utf8'));a=Api.__new__(Api);a.base=admin.base;a.headers={'Content-Type':'application/json','tenant-id':admin.headers['tenant-id']};r=a('/system/auth/login',{k:accounts['designer'][k] for k in ['username','password']});a.headers['Authorization']='Bearer '+r['accessToken'];engine='http://localhost:'+('8197' if suffix else '8189');origin='http://localhost:'+('8196' if suffix else '8080');checks=[]
def check(n,v):assert v,n;checks.append(n);print('PASS',n,flush=True)
def sso(api):
 v=uuid.uuid4().hex+uuid.uuid4().hex;g=api('/work/ai-studio/designer-session',{'challenge':hashlib.sha256(v.encode()).hexdigest(),'origin':origin});req=urllib.request.Request(engine+'/work-sso/consume',headers={'Origin':origin,'Content-Type':'application/x-www-form-urlencoded'},data=urllib.parse.urlencode({'code':g['code'],'verifier':v}).encode());text=urllib.request.urlopen(req).read().decode();return json.loads(re.search(r'work-sso-token",("[^"]+")',text).group(1))
token=sso(a);adminToken=sso(admin)
def native(path,data=None,t=token,method=None):
 req=urllib.request.Request(engine+'/admin/api/'+path,headers={'Authorization':'Bearer '+t,'Content-Type':'application/json'},data=None if data is None else json.dumps(data).encode(),method=method)
 try:r=urllib.request.urlopen(req,timeout=40)
 except urllib.error.HTTPError as e:r=e
 return json.load(r)
rows=native('workspace/default/application/1/100')['data'];items=rows.get('records',[]) if isinstance(rows,dict) else rows;name='个人创建与发布演示';app=next((x for x in items if x['name']==name),None)
if not app:
 r=native('workspace/default/application',{'name':name,'desc':'由个人设计者创建，演示新应用登记、管理员分发与员工使用。','type':'SIMPLE','folder_id':'default','dialogue_number':0,'prologue':'Work assistant','knowledge_id_list':[],'knowledge_setting':{'top_n':3,'similarity':0.5,'max_paragraph_char_number':5000,'search_mode':'embedding','no_references_setting':{'status':'ai_questioning','value':'{question}'}},'model_setting':{'no_references_prompt':'{question}','system':'请简短回答用户问题。'},'problem_optimization':False});assert r.get('code') in (0,200),r;check('Ordinary designer creates a native application',True);app=r['data']
else:check('Existing custom native app visible to its author',True)
id=app['id'];candidates=a('/work/portal/candidates')['items'];check('Unpublished custom AI omitted from distribution',not any(n['id']==id for n in candidates) if not app.get('is_publish') else True)
models=native('workspace/default/model_list',t=adminToken)['data']['model'];model=next(m for m in models if m['model_type']=='LLM');user=native('user/profile')['data']['id']
permission=native('workspace/default/resource_user_permission/resource/'+model['id']+'/resource/MODEL',[{'user_id':user,'permission':'VIEW'}],t=adminToken,method='PUT');check('Administrator shares only selected model use',permission.get('code') in (0,200))
data=native('workspace/default/application/'+id)['data'];data.update(model_id=model['id'],knowledge_id_list=[],model_params_setting={'temperature':0.1,'max_tokens':200},prologue='你好，请描述要处理的问题。');r=native('workspace/default/application/'+id,data,method='PUT');assert r.get('code') in (0,200),(r.get('code'),r.get('message'));r=native('workspace/default/application/'+id+'/publish',{},method='PUT');assert r.get('code') in (0,200),r;check('Author publishes own native application',True)
check('New published native AI discovered automatically',any(n['id']==id for n in a('/work/portal/candidates')['items']))
entry=admin('/work/portal/apps',{'kind':'AI','resourceId':id});entry=admin('/work/portal/apps/'+entry['id'],{'revision':entry['revision'],'name':'个人创建的 AI 助手（演示）','description':'原生设计者创建，管理员审核后分发。','accessMode':'INTERNAL','grants':[{'subjectType':'ROLE','subjectId':accounts['employee']['roleId'],'canUse':True,'canDesign':False,'canData':False,'canPublish':False,'useMode':'WRITE','dataScope':'OWN'}]},'PUT');admin('/work/portal/apps/'+entry['id']+'/publish',{'revision':entry['revision']});check('Custom native app distributed with unified grants',True)
(ROOT/('.runtime/appliance/portal-custom-native'+suffix+'.json')).write_text(json.dumps({'checks':checks,'applicationId':id,'entryId':entry['id']},ensure_ascii=False,indent=2),'utf8')
