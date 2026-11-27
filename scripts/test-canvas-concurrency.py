"""25 separate employee sessions: short business interaction test, excludes AI inference throughput."""
import json,secrets,time,concurrent.futures,threading,statistics,copy
from work_api import ROOT,Api
from composition_api import client
admin,suffix=client();folder=ROOT/'.runtime/appliance';state=json.loads((folder/('canvas-demo'+suffix+'.json')).read_text('utf8'));acfile=folder/('canvas-load-accounts'+suffix+'.json');accounts=json.loads(acfile.read_text('utf8')) if acfile.exists() else [{'username':'canvasload'+str(i).zfill(2),'password':'Wk!'+secrets.token_hex(6)} for i in range(1,26)]
roles=admin('/system/role/page?pageNo=1&pageSize=100')['list'];role=next((r for r in roles if r['code']=='canvas_load'),None);rid=role['id'] if role else admin('/system/role/create',{'name':'业务交互并发验收','code':'canvas_load','sort':99,'status':0})
admin('/system/permission/assign-role-menu',{'roleId':rid,'menuIds':[977000]});dept=next(d['id'] for d in admin('/system/dept/list') if d.get('status',0)==0)
for a in accounts:
 user=next((u for u in admin('/system/user/page?username='+a['username']+'&pageNo=1&pageSize=10')['list'] if u['username']==a['username']),None);a['id']=user['id'] if user else admin('/system/user/create',{**a,'nickname':'业务验收 '+a['username'],'deptId':dept,'postIds':[],'sex':0,'remark':'临时并发验收账号，测试后停用'});admin('/system/user/update-status',{'id':a['id'],'status':0},'PUT');admin('/system/permission/assign-user-role',{'userId':a['id'],'roleIds':[rid]})
acfile.write_text(json.dumps(accounts,indent=2),'utf8');entry='/work/portal/apps/'+state['entry'];original=admin(entry+'/management');grants=copy.deepcopy(original['grants'])+[{'subjectType':'ROLE','subjectId':rid,'canUse':True,'canDesign':False,'canData':False,'canPublish':False,'useMode':'WRITE','dataScope':'OWN'}]
admin(entry,{'revision':original['revision'],'name':original['name'],'description':original['description'],'accessMode':original['access_mode'],'grants':grants},'PUT');barrier=threading.Barrier(25);times=[];errors=[];rows=[];lock=threading.Lock()
def worker(account):
 try:
  a=Api.__new__(Api);a.base=admin.base;a.headers={'Content-Type':'application/json','tenant-id':admin.headers['tenant-id']};r=a('/system/auth/login',{k:account[k] for k in ['username','password']});a.headers['Authorization']='Bearer '+r['accessToken'];barrier.wait(45);end=time.monotonic()+30;created=False
  while time.monotonic()<end:
   for path in ['/work/portal/apps',entry,entry+'/entities/requests/rows','/work/portal/requests']:
    start=time.monotonic();a(path,timeout=20)
    with lock:times.append((time.monotonic()-start)*1000)
   if not created:
    row=a(entry+'/entities/requests/rows',{'name':'并发交互验收 '+account['username'],'category':'经费申请','amount':10,'date':'2026-11-26','description':'临时验收记录，检查完成后移除'})
    with lock:rows.append({'id':row['id'],'revision':row['revision']})
    created=True
   time.sleep(1)
 except Exception as e:
  with lock:errors.append({'user':account['username'],'error':str(e)})
  try:barrier.abort()
  except:pass
try:
 with concurrent.futures.ThreadPoolExecutor(max_workers=25) as pool:list(pool.map(worker,accounts))
finally:
 e=admin(entry+'/management');admin(entry,{'revision':e['revision'],'name':original['name'],'description':original['description'],'accessMode':original['access_mode'],'grants':original['grants']},'PUT')
 for row in rows:admin('/work/workspace/apps/'+state['app']+'/entities/requests/rows/'+row['id']+'?revision='+str(row['revision']),method='DELETE')
 for a in accounts:admin('/system/user/update-status',{'id':a['id'],'status':1},'PUT')
times.sort();result={'independentUsers':25,'seconds':30,'requests':len(times),'p95Milliseconds':round(times[int((len(times)-1)*.95)],2) if times else None,'maximumMilliseconds':round(max(times),2) if times else None,'errors':errors,'temporaryRowsRemoved':len(rows),'scope':'30 second mixed employee reads and creates; excludes BI-heavy and simultaneous AI inference capacity'};(folder/('canvas-concurrency'+suffix+'.json')).write_text(json.dumps(result,ensure_ascii=False,indent=2),'utf8');print(json.dumps(result,ensure_ascii=False));assert not errors
