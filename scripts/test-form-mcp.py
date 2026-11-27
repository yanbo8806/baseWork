"""Live check of resource-scoped MCP credentials, data minimization and revocation."""
import json
import uuid
import urllib.request
import urllib.error
from work_api import Api, ROOT

api=Api(); checks=[]
def check(name,ok):
    assert ok,name
    checks.append(name);print('PASS',name,flush=True)

def request(path,body=None,headers=None):
    req=urllib.request.Request('http://127.0.0.1:8080/admin-api/work/'+path,
        data=None if body is None else json.dumps(body).encode(),
        headers={'Content-Type':'application/json',**(headers or {})})
    try: response=urllib.request.urlopen(req,timeout=30)
    except urllib.error.HTTPError as e: response=e
    return json.load(response)

app=api('/work/forms/apps',{'name':'MCP授权边界验收','rules':[{'type':'input','title':'内部备注','field':'note','$required':True}],'flow':{'mode':'collect'}})
api('/work/forms/apps/'+app['id']+'/publish',{'revision':app['revision']})
token=app['publicPath'].split('/')[-1];page=request('forms-public/'+token)['data']
private_text='私有测试备注-'+uuid.uuid4().hex
request('forms-public/'+token,{'version':page['version'],'nonce':page['nonce'],'requestKey':uuid.uuid4().hex,'answers':{'note':private_text}})
credential=api('/work/forms/apps/'+app['id']+'/connector',{})['key']
def call(key,method='tools/call',params=None,tenant='999999'):
    return request('form-tools/mcp',{'jsonrpc':'2.0','id':1,'method':method,'params':params or {'name':'get_collection_summary','arguments':{}}},{'Authorization':'Bearer '+key,'tenant-id':tenant})

try:
    check('invalid MCP token rejected',call('work-form-invalid').get('code')==403)
    initialized=call(credential,'initialize',{'protocolVersion':'2025-03-26','capabilities':{},'clientInfo':{'name':'work-test','version':'1'}})
    check('standard MCP initialization succeeds',initialized['result']['protocolVersion']=='2025-03-26')
    advertised=call(credential,'tools/list')['result']['tools']
    check('only one bounded read-only tool is advertised',[t['name'] for t in advertised]==['get_collection_summary'])
    result=call(credential);facts=json.loads(result['result']['content'][0]['text'])
    check('query reads actual submitted data',facts['totalSubmissions']==1 and facts['application']==app['name'])
    check('no private free text is exposed',private_text not in json.dumps(result))
    another=json.loads((ROOT/'.runtime/lowcode-demo.json').read_text(encoding='utf-8'))['apps'][0]['id']
    altered=call(credential,params={'name':'get_collection_summary','arguments':{'appId':another,'tenantId':1}})
    bounded=json.loads(altered['result']['content'][0]['text'])
    check('forged tenant header and application argument cannot change the credential scope',bounded['application']==app['name'] and bounded['totalSubmissions']==1)
    check('unregistered business operations unavailable',call(credential,params={'name':'delete_customer','arguments':{}})['error']['code']==-32601)
    next_key=api('/work/forms/apps/'+app['id']+'/connector',{})['key']
    check('rotation immediately invalidates the old key',call(credential).get('code')==403 and 'result' in call(next_key))
    api('/work/forms/apps/'+app['id']+'/connector',method='DELETE')
    check('revocation immediately blocks the new key',call(next_key).get('code')==403)
finally:
    api('/work/forms/apps/'+app['id']+'/connector',method='DELETE')
    api('/work/forms/apps/'+app['id']+'/unpublish',{})
(ROOT/'.runtime/lowcode-mcp-verification.json').write_text(json.dumps({'checks':checks},indent=2),encoding='utf-8')
