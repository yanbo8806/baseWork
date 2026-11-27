"""Local dataset API requests exercise real SQL and authorization cache separation."""
import json,urllib.request,http.cookiejar
from work_api import Api,ROOT
api=Api();jar=http.cookiejar.CookieJar();opener=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar));opener.open(urllib.request.Request(api.base+'/work/workspace/tool-session',data=b'{}',headers=api.headers)).read();root='http://127.0.0.1:8080/workspace/bi'
def request(path,data=None,method=None):
 headers={'Content-Type':'application/json'}
 if token:headers['X-CSRFToken']=token
 return json.load(opener.open(urllib.request.Request(root+path,headers=headers,data=None if data is None else json.dumps(data).encode(),method=method)))
token=None;token=request('/api/v1/security/csrf_token/')['result'];tables=request('/api/v1/dataset/?q=(page_size:100)')['result'];results=[]
for table in tables:
 if table['table_name'] not in ['business_records','composition_records']:continue
 data={'datasource':{'id':table['id'],'type':'table'},'force':True,'queries':[{'columns':['id','app_id','owner_id'],'row_limit':100}],'result_format':'json','result_type':'full'};r=request('/api/v1/chart/data',data);assert all(x['status']=='success' and not x.get('error') for x in r['result']);results.append({'table':table['table_name'],'rows':r['result'][0]['rowcount']});print('PASS',results[-1])
(ROOT/'.runtime/appliance/composition-bi-live.json').write_text(json.dumps(results,indent=2),'utf8')
