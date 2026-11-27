"""Live public form persistence, versioning, ownership and native BPM checks."""
import json,uuid,urllib.request,urllib.error
from work_api import Api,ROOT,sql
api=Api();demo=Api('demo');checks=[]
def check(name,ok=True):assert ok,name;checks.append(name);print('PASS',name,flush=True)
opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))
def public(token,data=None):
 req=urllib.request.Request('http://127.0.0.1:8080/admin-api/work/forms-public/'+token,headers={'Content-Type':'application/json'},data=None if data is None else json.dumps(data).encode())
 try:response=opener.open(req,timeout=60)
 except urllib.error.HTTPError as e:response=e
 return json.load(response)
manifest=json.loads((ROOT/'.runtime/lowcode-demo.json').read_text(encoding='utf-8'));survey,signup,approval=manifest['apps']
token=survey['publicPath'].split('/')[-1];page=public(token)['data']
check('anonymous page contains only published presentation',not any(k in page['schema'] for k in ['flow','processKey']) and page['version']==1)
key=uuid.uuid4().hex;payload={'version':page['version'],'nonce':page['nonce'],'requestKey':key,'answers':{'satisfaction':'good','score':4,'comment':'API验收演示'}}
bad={**payload,'requestKey':uuid.uuid4().hex,'answers':{'score':4}}
check('server enforces required questions',public(token,bad)['code']==400)
result=public(token,payload);check('anonymous response persists successfully',result['code']==0)
again=public(token,payload);check('duplicate submission returns same receipt',again['data']['receipt']==result['data']['receipt'] and again['data']['replayed'])
check('same key with changed answers rejected',public(token,{**payload,'answers':{**payload['answers'],'score':2}})['code']==409)
check('employee cannot read another author submissions',demo('/work/forms/apps/'+survey['id']+'/submissions',raw=True)['code']==403)
record=next(r for r in api('/work/forms/apps/'+survey['id']+'/submissions') if r['id']==result['data']['receipt'])
check('stored answers match submitted values',record['answers']['score']==4 and record['status']=='COLLECTED')
app=api('/work/forms/apps/'+survey['id']);schema=app['schema'];schema['description']='已修改的草稿，尚未重新发布'
api('/work/forms/apps/'+survey['id'],{'revision':app['revision'],'schema':schema},method='PUT')
check('draft edits do not change published content',public(token)['data']['schema']['description']!='已修改的草稿，尚未重新发布')
check('stale save rejected',api('/work/forms/apps/'+survey['id'],{'revision':app['revision'],'schema':schema},method='PUT',raw=True)['code']==409)
app=api('/work/forms/apps/'+survey['id']);app['schema']['description']='这是可编辑的演示收集页，资料仅用于演示。';api('/work/forms/apps/'+survey['id'],{'revision':app['revision'],'schema':app['schema']},method='PUT')
token2=approval['publicPath'].split('/')[-1]
def submit_request(amount):
 p=public(token2)['data'];r=public(token2,{'version':p['version'],'nonce':p['nonce'],'requestKey':uuid.uuid4().hex,'answers':{'subject':'低代码联调演示','budget':amount,'details':'验证收集页到原生审批，不是真实费用'}});check('request submitted '+str(amount),r['code']==0);return r['data']['receipt']
low=submit_request(100);high=submit_request(1200)
records=api('/work/forms/apps/'+approval['id']+'/submissions');small=next(r for r in records if r['id']==low);large=next(r for r in records if r['id']==high)
check('condition bypasses approval for low budget',small['status']=='COLLECTED' and not small['processInstanceId'])
check('condition starts native BPM for high budget',bool(large['processInstanceId']) and large['status']=='PROCESSING')
tasks=demo('/bpm/task/todo-page?pageNo=1&pageSize=100')['list'];task=next(t for t in tasks if t.get('processInstance',{}).get('id')==large['processInstanceId'] or t.get('processInstanceId')==large['processInstanceId'])
demo('/bpm/task/approve',{'id':task['id'],'reason':'低代码演示验收通过','variables':{}},method='PUT')
status=next(r for r in api('/work/forms/apps/'+approval['id']+'/submissions') if r['id']==high)
check('native approval result returns to collection page',status['status']=='APPROVED')
api('/work/forms/apps/'+signup['id']+'/unpublish',{})
try:check('unpublishing immediately closes public endpoint',public(signup['publicPath'].split('/')[-1])['code']!=0)
finally:
 app=api('/work/forms/apps/'+signup['id']);api('/work/forms/apps/'+app['id']+'/publish',{'revision':app['revision']})
check('executable form schema is rejected',api('/work/forms/apps',{**schema,'rules':[{'type':'input','field':'bad','title':'恶意脚本','on':{'change':'fetch(\"/secret\")'}}]},raw=True)['code']==400)
old=api.headers['tenant-id'];api.headers['tenant-id']='162'
try:check('cross-tenant application access rejected',api('/work/forms/apps/'+survey['id'],raw=True)['code']==403)
finally:api.headers['tenant-id']=old
(ROOT/'.runtime/lowcode-api-verification.json').write_text(json.dumps({'checks':checks,'surveySubmission':result['data']['receipt'],'approvalSubmission':high,'processInstanceId':large['processInstanceId']},ensure_ascii=False,indent=2),encoding='utf-8')
