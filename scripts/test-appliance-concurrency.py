"""25 independent business identities; short mixed-load smoke test, NOT a 60-minute capacity certification."""
import concurrent.futures,json,time,secrets,urllib.request,statistics,threading,uuid
from work_api import Api,ROOT
admin=Api();folder=ROOT/'.runtime/appliance';credentials=folder/'load-accounts.json'
accounts=json.loads(credentials.read_text(encoding='utf8')) if credentials.exists() else [{'username':'workload'+str(i).zfill(2),'password':'Wk!'+secrets.token_hex(6)} for i in range(1,26)]
credentials.write_text(json.dumps(accounts,indent=2),encoding='utf8')
roles=admin('/system/role/page?pageNo=1&pageSize=100')['list'];role=next((r for r in roles if r['code']=='work_appliance_load'),None)
roleid=role['id'] if role else admin('/system/role/create',{'name':'一体机并发验收','code':'work_appliance_load','sort':99,'status':0,'remark':'仅用于独立账号并发验收，测试后停用账号'})
admin('/system/permission/assign-role-menu',{'roleId':roleid,'menuIds':[976000,976001,976002,976003]})
for account in accounts:
    users=admin('/system/user/page?username='+account['username']+'&pageNo=1&pageSize=10')['list'];user=next((u for u in users if u['username']==account['username']),None)
    uid=user['id'] if user else admin('/system/user/create',{**account,'nickname':'验收用户 '+account['username'],'deptId':104,'postIds':[],'sex':0,'remark':'一体机自动验收账号'})
    account['id']=uid;admin('/system/user/update-status',{'id':uid,'status':0},'PUT');admin('/system/permission/assign-user-role',{'userId':uid,'roleIds':[roleid]})
credentials.write_text(json.dumps(accounts,indent=2),encoding='utf8')
barrier=threading.Barrier(25);latencies=[];errors=[];lock=threading.Lock();duration=30
def user_run(account):
    headers={'Content-Type':'application/json','tenant-id':'1'}
    def call(path,data=None,method=None):
        start=time.monotonic();request=urllib.request.Request(admin.base+path,data=None if data is None else json.dumps(data).encode(),headers=headers,method=method)
        result=json.load(urllib.request.urlopen(request,timeout=30))
        if result['code']!=0:raise RuntimeError(str(result['code'])+' '+str(result.get('msg')))
        if '/auth/' not in path:
            with lock:latencies.append((time.monotonic()-start)*1000)
        return result['data']
    try:
        login=call('/system/auth/login',{'username':account['username'],'password':account['password']});headers['Authorization']='Bearer '+login['accessToken']
        app=call('/work/workspace/apps',{'name':'并发验收 '+account['username']});barrier.wait(timeout=45);deadline=time.monotonic()+duration
        count=0
        while time.monotonic()<deadline:
            call('/work/workspace/bootstrap');call('/work/workspace/apps/'+app['id']+'/records')
            if count%5==0:call('/work/workspace/apps/'+app['id']+'/records',{'name':'验收记录 '+str(count),'department':'验证','budget':100,'spent':20,'status':'进行中'})
            if count%10==0:
                app=call('/work/workspace/apps/'+app['id'],{'revision':app['revision'],'schema':app['schema']},'PUT');call('/work/workspace/apps/'+app['id']+'/publish',{'revision':app['revision']})
            count+=1;time.sleep(1)
        call('/system/auth/logout',{})
        return count
    except Exception as error:
        with lock:errors.append({'user':account['username'],'error':str(error)})
        try:barrier.abort()
        except:pass
        return 0
try:
    start=time.monotonic()
    with concurrent.futures.ThreadPoolExecutor(max_workers=25) as pool:rounds=list(pool.map(user_run,accounts))
    latencies.sort();result={'independentUsers':25,'activeSecondsPerUser':duration,'requests':len(latencies),'errors':errors,'rounds':sum(rounds),'wallSeconds':round(time.monotonic()-start,2),'p95Milliseconds':round(latencies[int((len(latencies)-1)*.95)],2) if latencies else None,'maximumMilliseconds':round(max(latencies),2) if latencies else None,'scope':'30-second business API mixed load; not BI-heavy/AI inference throughput or 60-minute acceptance'}
    (folder/'concurrency-verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8');print(json.dumps(result,ensure_ascii=False));assert not errors
finally:
    for account in accounts:
        if account.get('id'):admin('/system/user/update-status',{'id':account['id'],'status':1},'PUT')
