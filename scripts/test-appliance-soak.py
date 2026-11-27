"""25 distinct users, real model publication/CRUD, occasional BI/SQL and one local AI report."""
import concurrent.futures,json,time,secrets,urllib.request,urllib.error,threading,uuid,argparse,http.cookiejar
from work_api import Api,ROOT
parser=argparse.ArgumentParser();parser.add_argument('--seconds',type=int,default=3600);args=parser.parse_args();admin=Api();folder=ROOT/'.runtime/appliance';accounts=json.loads((folder/'load-accounts.json').read_text('utf8'));evidence=json.loads((folder/'application-verification.json').read_text('utf8'));checks=[]
roles=admin('/system/role/page?pageNo=1&pageSize=100')['list'];roleid=next(r for r in roles if r['code']=='work_appliance_load')['id'];admin('/system/permission/assign-role-menu',{'roleId':roleid,'menuIds':[976000,976001,976002,976003,976004]})
for i,a in enumerate(accounts):
 admin('/system/user/update-status',{'id':a['id'],'status':0},'PUT');admin('/system/permission/assign-user-role',{'userId':a['id'],'roleIds':[roleid]})
 if i<3:admin('/work/workspace/tool-grants/'+str(a['id']),{'biRole':'AUTHOR' if i==0 else 'VIEWER','databaseRole':'NONE'},'PUT')
barrier=threading.Barrier(25);lock=threading.Lock();timings={};errors=[];apps=[];reports=[];start=time.monotonic();report_id=None
def metric(group,ms):
 with lock:timings.setdefault(group,[]).append(ms)
def worker(index):
 account=accounts[index];headers={'Content-Type':'application/json','tenant-id':'1'};jar=http.cookiejar.CookieJar();opener=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar));created=None
 def call(path,data=None,method=None,group='business'):
  stamp=time.monotonic();result=json.load(opener.open(urllib.request.Request(admin.base+path,data=None if data is None else json.dumps(data).encode(),method=method,headers=headers),timeout=60))
  if result.get('code')!=0:raise RuntimeError(path+': '+str(result.get('code'))+' '+str(result.get('msg')))
  metric(group,(time.monotonic()-stamp)*1000);return result['data']
 def bi(path,data=None,method=None):
  stamp=time.monotonic();h={'Content-Type':'application/json'}
  if data is not None:
   token=json.load(opener.open('http://127.0.0.1:8080/workspace/bi/api/v1/security/csrf_token/'))['result'];h['X-CSRFToken']=token;h['Referer']='http://127.0.0.1:8080/workspace/bi/'
  try:response=opener.open(urllib.request.Request('http://127.0.0.1:8080/workspace/bi'+path,data=None if data is None else json.dumps(data).encode(),method=method,headers=h),timeout=60)
  except urllib.error.HTTPError as e:raise RuntimeError(path+' '+str(e.code)+' '+e.read().decode()[:1200])
  result=json.load(response);metric('sql' if '/sqllab/' in path else 'bi',(time.monotonic()-stamp)*1000);return result
 try:
  login=call('/system/auth/login',{'username':account['username'],'password':account['password']},group='setup');headers['Authorization']='Bearer '+login['accessToken'];refresh=login['refreshToken'];expires=time.monotonic()+1200
  created=call('/work/workspace/apps',{'name':'持续验收 '+account['username']},group='setup');aid=created['id'];base='/work/workspace/apps/'+aid
  with lock:apps.append(aid)
  definition={'entities':[{'key':'tasks','name':'项目任务','fields':[{'key':'name','label':'任务名称','type':'text','required':True},{'key':'amount','label':'预算','type':'number','required':True,'min':0},{'key':'status','label':'状态','type':'select','options':['待办','完成'],'required':True}],'approval':{'enabled':False}}],'pages':[]}
  model=call(base+'/model',{'revision':0,'definition':definition},'PUT',group='setup');model=call(base+'/model/publish',{'revision':model['revision']},group='setup');record=call(base+'/entities/tasks/rows',{'name':'持续验证任务','amount':120,'status':'待办'},group='setup')
  if index<3:call('/work/workspace/tool-session',{},group='setup')
  barrier.wait(timeout=90);deadline=time.monotonic()+args.seconds;count=0
  while time.monotonic()<deadline:
   if time.monotonic()>expires:
    token=call('/system/auth/refresh-token?refreshToken='+refresh,{},group='setup');headers['Authorization']='Bearer '+token['accessToken'];refresh=token['refreshToken'];expires=time.monotonic()+1200
    if index<3:call('/work/workspace/tool-session',{},group='setup')
   call('/work/workspace/bootstrap');call(base+'/entities/tasks/rows?page=1&perPage=20&search=')
   if count%4==0:record=call(base+'/entities/tasks/rows/'+record['id'],{**record,'amount':count+120},'PUT')
   if count%30==0:
    model=call(base+'/model',{'revision':model['revision'],'definition':model['definition']},'PUT');model=call(base+'/model/publish',{'revision':model['revision']})
   if index<3 and count%15==0:bi('/api/v1/dashboard/1');bi('/api/v1/chart/1')
   if index==0 and count%60==0:
    result=bi('/api/v1/sqllab/execute/',{'database_id':1,'sql':'SELECT COUNT(*) AS projects, SUM(budget) AS budget FROM work_projects.project_ledger','schema':'work_projects','runAsync':False,'queryLimit':100,'expand_data':True});assert result.get('status')!='failed',result
   count+=1;time.sleep(2)
  call('/system/auth/logout',{},group='setup');return count
 except Exception as error:
  with lock:errors.append({'user':account['username'],'error':str(error)})
  try:barrier.abort()
  except Exception:pass
  return 0
def progress():
 with lock:
  result={'elapsedSeconds':round(time.monotonic()-start),'users':25,'samples':{k:len(v) for k,v in timings.items()},'errors':errors.copy(),'latencies':{k:{'p95Milliseconds':sorted(v)[int((len(v)-1)*.95)],'maximumMilliseconds':max(v)} for k,v in timings.items() if v}}
 (folder/'soak-progress.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),'utf8');print(json.dumps(result,ensure_ascii=False),flush=True)
try:
 with concurrent.futures.ThreadPoolExecutor(max_workers=25) as pool:
  futures=[pool.submit(worker,i) for i in range(25)]
  # Small AI workload runs alongside office operations, using actual local materials.
  report=admin('/work/workspace/apps/'+evidence['appId']+'/research',{'title':'生产线改进与数字化实施建议','cutoff':'2026-11-25','documents':[evidence['documentId']],'includeAi':True,'requestKey':uuid.uuid4().hex});report_id=report['id']
  while not all(f.done() for f in futures):time.sleep(30);progress()
  rounds=[f.result() for f in futures]
 admin=Api()
 result={'users':25,'activeSecondsPerUser':args.seconds,'elapsedSeconds':round(time.monotonic()-start),'errors':errors,'rounds':sum(rounds),'groups':{},'aiReportId':report_id,'aiReportStatus':admin('/work/workspace/reports/'+report_id)['status']}
 for group,values in timings.items():
  values.sort();result['groups'][group]={'requests':len(values),'p95Milliseconds':round(values[int((len(values)-1)*.95)],2),'maximumMilliseconds':round(max(values),2)}
 (folder/'soak-verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),'utf8');assert not errors,result
finally:
 admin=Api()
 for a in accounts:
  if a in accounts[:3]:admin('/work/workspace/tool-grants/'+str(a['id']),{'biRole':'NONE','databaseRole':'NONE'},'PUT')
  admin('/system/user/update-status',{'id':a['id'],'status':1},'PUT')
 (folder/'soak-fixtures.json').write_text(json.dumps({'apps':apps,'aiReportId':report_id}), 'utf8')
