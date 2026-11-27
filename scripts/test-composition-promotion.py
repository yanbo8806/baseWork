"""Submit real collection evidence; observe deterministic checks and native approval before any write."""
import json,uuid,time,urllib.request,urllib.error
from work_api import Api,ROOT
from composition_api import client
api,edition=client();m=json.loads((ROOT/('.runtime/appliance/composition-demo'+edition+'.json')).read_text('utf8'));base='/work/workspace/apps/'+m['appId'];token=m['publicPath'].split('/')[-1];endpoint=api.base+'/work/forms-public/'+token;checks=[]
def check(name,value):assert value,name;checks.append(name);print('PASS',name,flush=True)
def public(data=None):
 r=json.load(urllib.request.urlopen(urllib.request.Request(endpoint,data=None if data is None else json.dumps(data,ensure_ascii=False).encode(),headers={'Content-Type':'application/json'}),timeout=90));assert r['code']==0,r.get('msg');return r['data']
page=public();boundary='work'+uuid.uuid4().hex;filename='晋升资格证明（演示）.md';content='本文件是虚构演示证明。EMP001张晨当前P3，任职3年，绩效92分，培训32学时，岗位证书有效，申请P4。各项数据应与档案和真实证明人工核对；本文件不构成正式晋升批准。'
payload=('--'+boundary+'\r\nContent-Disposition: form-data; name="nonce"\r\n\r\n'+page['nonce']+'\r\n--'+boundary+'\r\nContent-Disposition: form-data; name="file"; filename="'+filename+'"\r\nContent-Type: text/plain\r\n\r\n'+content+'\r\n--'+boundary+'--\r\n').encode();uploaded=json.load(urllib.request.urlopen(urllib.request.Request(endpoint+'/attachments',data=payload,headers={'Content-Type':'multipart/form-data; boundary='+boundary})));check('Evidence file accepted in collection session',uploaded['code']==0)
answers={'employee_no':'EMP001','name':'张晨（演示）','current_grade':'P3','target_grade':'P4','years':3,'score':92,'hours':32,'certificate':'有效'};request={'nonce':page['nonce'],'version':page['version'],'requestKey':uuid.uuid4().hex,'answers':answers,'attachments':[uploaded['data']['id']]};receipt=public(request);check('Duplicate submission reuses receipt',public(request)['receipt']==receipt['receipt'])
out={'checks':checks,'receipt':receipt['receipt'],'appId':m['appId'],'flowId':m['flowId']};(ROOT/('.runtime/appliance/composition-run'+edition+'.json')).write_text(json.dumps(out,ensure_ascii=False,indent=2),'utf8');print('Submitted; persistent run will be inspected as it progresses.',flush=True)
