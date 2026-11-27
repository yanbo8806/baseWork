import json,uuid,urllib.request
from work_api import Api,ROOT
api=Api();reviewer=Api('demo');app=json.loads((ROOT/'.runtime/lowcode-gallery.json').read_text(encoding='utf-8'))['apps'][0]
url='http://localhost:8080/admin-api/work/forms-public/'+app['publicPath'].split('/')[-1]
page=json.load(urllib.request.urlopen(url))['data']
answers={'subject':'两级审批验收 · 演示采购','department':'technology','contact':'演示测试','phone':'13800000007','item':'ST-100','quantity':12,'unit_price':680,'shipping':0,'delivery':'2026-12-15','urgent':'no','details':'虚构申请，用于验证两级原生审批'}
result=json.load(urllib.request.urlopen(urllib.request.Request(url,data=json.dumps({'version':page['version'],'nonce':page['nonce'],'requestKey':uuid.uuid4().hex,'answers':answers}).encode(),headers={'Content-Type':'application/json'})))
assert result['code']==0,result
def record():return next(r for r in api('/work/forms/apps/'+app['id']+'/submissions') if r['id']==result['data']['receipt'])
submission=record();assert submission['answers']['total']==8160 and submission['status']=='PROCESSING'
def task(client):return next(t for t in client('/bpm/task/todo-page?pageNo=1&pageSize=100')['list'] if t.get('processInstance',{}).get('id')==submission['processInstanceId'] or t.get('processInstanceId')==submission['processInstanceId'])
reviewer('/bpm/task/approve',{'id':task(reviewer)['id'],'reason':'第一步：需求核实通过（演示）','variables':{}},method='PUT')
assert record()['status']=='PROCESSING','Second reviewer must still be required'
api('/bpm/task/approve',{'id':task(api)['id'],'reason':'第二步：预算复核通过（演示）','variables':{}},method='PUT')
assert record()['status']=='APPROVED'
(ROOT/'.runtime/lowcode-gallery-approval.json').write_text(json.dumps({'submission':result['data']['receipt'],'processInstanceId':submission['processInstanceId'],'total':8160,'checks':['calculated total starts approval','first approval does not bypass second reviewer','second native approval completes the form process']},indent=2),encoding='utf-8')
print('PASS calculated budget triggers two sequential native approvals')
