import json,http.cookiejar,urllib.request,urllib.error
from work_api import Api,ROOT
admin=Api();demo=Api('demo');m=json.loads((ROOT/'.runtime/appliance/composition-demo.json').read_text('utf8'));base='/work/workspace/apps/'+m['appId'];prior=next((x for x in admin(base+'/members') if x['userId']==demo.user),None);grants=admin('/work/workspace/tool-grants');old=next((g for g in grants if g['userId']==demo.user),None);checks=[]
try:
 admin('/work/workspace/tool-grants/'+str(demo.user),{'biRole':'AUTHOR','databaseRole':'NONE'},'PUT');admin(base+'/members/'+str(demo.user),{'role':'VIEWER','rowScope':'OWN'},'PUT')
 jar=http.cookiejar.CookieJar();opener=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar));opener.open(urllib.request.Request(demo.base+'/work/workspace/tool-session',headers=demo.headers,data=b'{}')).read();origin='http://127.0.0.1:8080/workspace/bi';token=None
 def req(path,data=None):
  headers={'Content-Type':'application/json'}
  if token:headers['X-CSRFToken']=token
  try:return json.load(opener.open(urllib.request.Request(origin+path,headers=headers,data=None if data is None else json.dumps(data).encode()),timeout=90))
  except urllib.error.HTTPError as e:raise RuntimeError(e.read().decode())
 token=req('/api/v1/security/csrf_token/')['result'];tables=req('/api/v1/dataset/?q=(page_size:100)')['result'];table=next(x for x in tables if x['table_name']=='composition_records');payload={'datasource':{'id':table['id'],'type':'table'},'force':False,'queries':[{'columns':['id','app_id','owner_id'],'row_limit':1000}],'result_format':'json','result_type':'full'}
 def rows():
  result=req('/api/v1/chart/data',payload)['result'][0];assert result['status']=='success',result;return result['data']
 own=rows();assert not any(r['app_id']==m['appId'] for r in own);checks.append('BI own-row filter hides owner records')
 admin(base+'/members/'+str(demo.user),{'role':'VIEWER','rowScope':'ALL'},'PUT');allrows=rows();assert any(r['app_id']==m['appId'] for r in allrows);checks.append('BI current scope changes without reusing stale cached rows')
 databases=req('/api/v1/database/?q=(page_size:100)')['result'];database=next(d for d in databases if d['database_name']=='Work 项目分析库')
 def query():
  r=req('/api/v1/sqllab/execute/',{'database_id':database['id'],'sql':"SELECT employee_no FROM (SELECT JSON_UNQUOTE(JSON_EXTRACT(data_json,'$.employee_no')) employee_no FROM composition_records WHERE app_id='"+m['appId']+"') a",'schema':'work_projects','runAsync':False,'queryLimit':100,'expand_data':True});return r
 before=query();assert before.get('data'),before
 admin(base+'/members/'+str(demo.user),{'role':'REMOVE','rowScope':'ALL'},'PUT');assert not any(r['app_id']==m['appId'] for r in rows());after=query();assert not after.get('data'),after;checks.append('SQL Lab subquery and chart honor immediate application revocation')
 (ROOT/'.runtime/appliance/composition-bi-scope-evidence.json').write_text(json.dumps({'checks':checks},ensure_ascii=False,indent=2),'utf8');print('PASS',checks)
finally:
 admin(base+'/members/'+str(demo.user),{'role':prior['role'] if prior else 'REMOVE','rowScope':prior['rowScope'] if prior else 'ALL'},'PUT');admin('/work/workspace/tool-grants/'+str(demo.user),{'biRole':old['biRole'] if old else 'NONE','databaseRole':old['databaseRole'] if old else 'NONE'},'PUT')
