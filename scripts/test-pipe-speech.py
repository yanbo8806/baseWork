"""Test real offline ASR with synthetic Mandarin, then persist a reviewed native CRM followup."""
import json,urllib.request,uuid
from pathlib import Path
from datetime import datetime,timedelta
ROOT=Path(__file__).resolve().parents[1];FOLDER=ROOT/'.runtime/pipe-erp';state=json.loads((FOLDER/'instance/installation.json').read_text('utf8'));assert state['company']=='管材ERP验收企业' and state['port']==8190
demo=json.loads((FOLDER/'advanced-demo.json').read_text('utf8'));assert demo['purpose']=='pipe-erp-qa'
account=json.loads((FOLDER/'instance/bootstrap-admin.json').read_text('utf8'));BASE='http://127.0.0.1:8190/admin-api';headers={'Content-Type':'application/json','tenant-id':str(state['tenantId'])}
def call(path,data):
 result=json.load(urllib.request.urlopen(urllib.request.Request(BASE+path,data=json.dumps(data,ensure_ascii=False).encode(),headers=headers),timeout=90))
 if result.get('code')!=0:raise RuntimeError(str(result.get('msg')))
 return result['data']
token=call('/system/auth/login',{k:account[k] for k in ('username','password')});headers['Authorization']='Bearer '+token['accessToken']
wav=(FOLDER/'visit-synthetic.wav').read_bytes();boundary=uuid.uuid4().hex;crlf=bytes([13,10]);body=('--'+boundary).encode()+crlf+b'Content-Disposition: form-data; name="file"; filename="synthetic.wav"'+crlf+b'Content-Type: audio/wav'+crlf+crlf+wav+crlf+('--'+boundary+'--').encode()+crlf
response=json.load(urllib.request.urlopen(urllib.request.Request(BASE+'/work/pipe/advanced/speech',data=body,headers={**headers,'Content-Type':'multipart/form-data; boundary='+boundary}),timeout=90));assert response['code']==0,response.get('msg');result=response['data'];text=result['text'];assert len(text)>10
assert any(word in text for word in ['客户','管材','报价','样品']),text
draft=call('/work/pipe/advanced/captures',{'sourceType':'VOICE','transcript':text})['draft']
followup=call('/work/pipe/advanced/captures/'+draft['id']+'/confirm',{'revision':1,'customerId':demo['customerId'],'summary':text,'nextAction':'发送报价，安排样品','nextTime':(datetime.now()+timedelta(days=3)).strftime('%Y-%m-%d %H:%M:%S')})
verification={'version':state['version'],'engine':result['engine'],'input':'Windows synthetic Mandarin; not client recording','transcript':text,'checks':['Real WAV decoded by local Vosk','Recognized text includes expected business vocabulary','Voice transcript becomes reviewable draft','Reviewed draft persisted in native CRM'],'count':4,'followupId':followup}
(FOLDER/'speech-verification.json').write_text(json.dumps(verification,ensure_ascii=False,indent=2),'utf8');print(json.dumps(verification,ensure_ascii=False))
