import json,uuid,urllib.request
from work_api import Api,ROOT
api=Api();checks=[]
def check(name,condition):assert condition,name;checks.append(name);print('PASS',name,flush=True)
def public(token,body=None):
 req=urllib.request.Request('http://localhost:8080/admin-api/work/forms-public/'+token,data=None if body is None else json.dumps(body).encode(),headers={'Content-Type':'application/json'})
 return json.load(urllib.request.urlopen(req,timeout=60))
apps=json.loads((ROOT/'.runtime/lowcode-gallery.json').read_text(encoding='utf-8'))['apps'];purchase=apps[0];service=apps[1]
token=purchase['publicPath'].split('/')[-1];page=public(token)['data']
check('published layout and field logic retained',len(page['schema']['layout']['steps'])==3 and page['schema']['fieldConfig']['total']['compute']['operator']=='add')
body={'version':page['version'],'nonce':page['nonce'],'requestKey':uuid.uuid4().hex,'answers':{'subject':'扩展验收 · 自动核算','department':'technology','contact':'演示测试','phone':'13800000004','item':'传感器','quantity':2,'unit_price':100,'subtotal':1,'shipping':20,'total':1,'delivery':'2026-12-12','urgent':'no','urgent_reason':'隐藏的恶意值','details':'虚构测试申请'}}
bad={**body,'requestKey':uuid.uuid4().hex,'answers':{**body['answers'],'phone':'bad'}}
check('server rejects invalid phone format',public(token,bad)['code']==400)
result=public(token,body);check('extended form submits successfully',result['code']==0)
record=next(r for r in api('/work/forms/apps/'+purchase['id']+'/submissions') if r['id']==result['data']['receipt'])
check('server recalculates totals instead of trusting browser',record['answers']['subtotal']==200 and record['answers']['total']==220)
check('hidden field input is discarded', 'urgent_reason' not in record['answers'])
check('recalculated total determines approval branch',record['status']=='COLLECTED')
page=public(token)['data'];required={**body,'nonce':page['nonce'],'requestKey':uuid.uuid4().hex,'answers':{**body['answers'],'urgent':'yes'}};required['answers'].pop('urgent_reason')
check('conditionally shown required field validated',public(token,required)['code']==400)
app=api('/work/forms/apps/'+service['id']);copy=api('/work/forms/apps/'+service['id']+'/copy',{})
check('copy creates an unpublished independent app',copy['id']!=app['id'] and not copy['published'] and copy['schema']['rules']==app['schema']['rules'])
row=api('/work/forms/apps/'+service['id']+'/submissions')[0]
api('/work/forms/apps/'+service['id']+'/submissions/'+row['id'],{'revision':row['handlingRevision'],'stage':'ACTIVE','note':'扩展验收：已核对设备现象'},method='PUT')
check('handling activity saved',api('/work/forms/apps/'+service['id']+'/submissions/'+row['id']+'/activity')[0]['note']=='扩展验收：已核对设备现象')
check('stale handling update rejected',api('/work/forms/apps/'+service['id']+'/submissions/'+row['id'],{'revision':row['handlingRevision'],'stage':'DONE','note':'过时提交'},method='PUT',raw=True)['code']==409)
demo=Api('demo');check('other author cannot alter handling',demo('/work/forms/apps/'+service['id']+'/submissions/'+row['id'],{'revision':row['handlingRevision']+1,'stage':'DONE','note':'越权'},method='PUT',raw=True)['code']==403)
limited=api('/work/forms/apps',{'name':'收集限额验收','rules':[{'type':'input','field':'name','title':'名称','$required':True}],'collection':{'limit':1},'flow':{'mode':'collect'}})
limited=api('/work/forms/apps/'+limited['id']+'/publish',{'revision':limited['revision']});t=limited['publicPath'].split('/')[-1];p=public(t)['data'];v={'version':p['version'],'nonce':p['nonce'],'requestKey':uuid.uuid4().hex,'answers':{'name':'演示'}}
first=public(t,v);check('collection limit first submission accepted',first['code']==0)
check('collection limit blocks additional page sessions',public(t)['code']==400)
check('idempotent receipt survives reaching collection limit',public(t,v)['data']['receipt']==first['data']['receipt'])
api('/work/forms/apps/'+limited['id']+'/unpublish',{})
(ROOT/'.runtime/lowcode-gallery-api-verification.json').write_text(json.dumps({'checks':checks},indent=2),encoding='utf-8')
