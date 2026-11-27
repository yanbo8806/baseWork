import json,copy,http.cookiejar,urllib.request,urllib.error
from work_api import ROOT,Api
from composition_api import client
admin,suffix=client();state=json.loads((ROOT/('.runtime/appliance/portal-demo'+suffix+'.json')).read_text('utf8'));account=json.loads((ROOT/('.runtime/appliance/portal-accounts'+suffix+'.json')).read_text('utf8'))['data'];a=Api.__new__(Api);a.base=admin.base;a.headers={'Content-Type':'application/json','tenant-id':admin.headers['tenant-id']};r=a('/system/auth/login',{k:account[k] for k in ['username','password']});a.headers['Authorization']='Bearer '+r['accessToken'];a.user=r['userId'];entry='/work/portal/apps/'+state['business'];original=admin(entry+'/management');checks=[]
def check(n,v):assert v,n;checks.append(n);print('PASS',n,flush=True)
old=next((r for r in admin('/work/workspace/tool-grants') if r['userId']==a.user),None)
def setRights(**rights):
 e=admin(entry+'/management');grants=copy.deepcopy(original['grants'])
 for g in grants:
  if g['subjectType']=='USER' and g['subjectId']==a.user:g.update(rights)
 admin(entry,{'revision':e['revision'],'name':e['name'],'description':e['description'],'accessMode':e['access_mode'],'grants':grants},'PUT')
try:
 admin('/work/workspace/tool-grants/'+str(a.user),{'biRole':'AUTHOR','databaseRole':'NONE'},'PUT')
 jar=http.cookiejar.CookieJar();opener=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar));opener.open(urllib.request.Request(a.base+'/work/workspace/tool-session',headers=a.headers,data=b'{}')).read();origin=a.base.removesuffix('/admin-api')+'/workspace/bi';token=None
 def req(path,data=None):
  headers={'Content-Type':'application/json'}
  if token:headers['X-CSRFToken']=token
  try:return json.load(opener.open(urllib.request.Request(origin+path,headers=headers,data=None if data is None else json.dumps(data).encode()),timeout=90))
  except urllib.error.HTTPError as e:raise RuntimeError(e.read().decode()[:400])
 token=req('/api/v1/security/csrf_token/')['result'];db=next(d for d in req('/api/v1/database/?q=(page_size:100)')['result'] if d['database_name']=='Work 项目分析库')
 def query():return req('/api/v1/sqllab/execute/',{'database_id':db['id'],'sql':"SELECT id,owner_id FROM business_records WHERE app_id='"+state['app']+"'",'schema':'work_projects','runAsync':False,'queryLimit':1000,'expand_data':True}).get('data',[])
 check('BI all-data grant sees employee applications',len(query())>0)
 setRights(canData=False,canDesign=True,canUse=False);check('Design permission alone cannot read BI data',query()==[])
 setRights(canData=True,canDesign=False,dataScope='OWN');check('BI own-row filter excludes other employees',all(int(r['owner_id'])==a.user for r in query()))
 setRights(canData=True,dataScope='DEPT');check('BI department scope includes authorized same-department applications',len(query())>0)
 setRights(canData=False,canDesign=False);check('Existing BI session honors live revocation',query()==[])
finally:
 e=admin(entry+'/management');admin(entry,{'revision':e['revision'],'name':e['name'],'description':e['description'],'accessMode':e['access_mode'],'grants':original['grants']},'PUT');admin('/work/workspace/tool-grants/'+str(a.user),{'biRole':old['biRole'] if old else 'NONE','databaseRole':old['databaseRole'] if old else 'NONE'},'PUT')
(ROOT/('.runtime/appliance/portal-bi'+suffix+'.json')).write_text(json.dumps({'checks':checks},ensure_ascii=False,indent=2),'utf8')
