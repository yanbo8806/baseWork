import uuid,json,urllib.request,urllib.error
from work_api import Api,ROOT
a=Api();m=json.loads((ROOT/'.runtime/appliance/composition-demo.json').read_text('utf8'));endpoint=a.base+'/work/forms-public/'+m['publicPath'].split('/')[-1];checks=[]
def request(path='',data=None,content='application/json'):
 if isinstance(data,dict):data=json.dumps(data).encode()
 try:return json.load(urllib.request.urlopen(urllib.request.Request(endpoint+path,data=data,headers={'Content-Type':content})))
 except urllib.error.HTTPError as e:return json.load(e)
one=request()['data'];two=request()['data'];boundary='work'+uuid.uuid4().hex
payload=('--'+boundary+'\r\nContent-Disposition: form-data; name="nonce"\r\n\r\n'+one['nonce']+'\r\n--'+boundary+'\r\nContent-Disposition: form-data; name="file"; filename="proof.md"\r\nContent-Type: text/plain\r\n\r\n虚构的附件会话隔离验证，不提交晋升申请。\r\n--'+boundary+'--\r\n').encode();result=request('/attachments',payload,'multipart/form-data; boundary='+boundary);assert result['code']==0,result
response=request(data={'nonce':two['nonce'],'version':two['version'],'requestKey':uuid.uuid4().hex,'answers':{'employee_no':'ATTACHMENT-TEST','name':'验证','current_grade':'P3','target_grade':'P4','years':3,'score':90,'hours':30,'certificate':'有效'},'attachments':[result['data']['id']]});assert response['code']!=0,response;checks.append('Attachment from another filling session cannot bind to submission')
bad=payload.replace(one['nonce'].encode(),('X'*32).encode());assert request('/attachments',bad,'multipart/form-data; boundary='+boundary)['code']!=0;checks.append('Invalid page nonce cannot upload evidence')
(ROOT/'.runtime/appliance/composition-attachments.json').write_text(json.dumps({'checks':checks},ensure_ascii=False,indent=2),'utf8');print('PASS',checks)
