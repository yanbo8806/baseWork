"""Assert module subscriptions, direct API access and native tenant report isolation."""
import json
import sys
from work_api import Api, ROOT
sys.stdout.reconfigure(encoding='utf-8')
admin=Api();manifest=json.loads((ROOT/'.runtime/module-tenants.json').read_text('utf8'));clients={};checks=[]
def check(name,ok):
    assert ok,name
    checks.append(name);print('PASS',name,flush=True)
for t in manifest['tenants']:
    c=Api.__new__(Api);c.base=admin.base;c.headers={'Content-Type':'application/json','tenant-id':str(t['id'])}
    login=c('/system/auth/login',{'username':t['username'],'password':t['password']});c.headers['Authorization']='Bearer '+login['accessToken'];c.user=login['userId'];clients[t['code']]=c
    codes={m['code'] for m in c('/work/modules/current')['modules']}
    expected={'mall':{'mall','member','pay'},'ai':{'ai1','ai'},'report':{'report'}}[t['code']]
    check(t['code']+' exposes only subscribed modules',codes==expected)
    check(t['code']+' cannot configure platform bundles',c('/work/modules/catalog',raw=True)['code']!=0)
    check(t['code']+' cannot read CRM without subscription',c('/crm/customer/page?pageNo=1&pageSize=5',raw=True)['code']!=0)
paths={'mall':'/product/spu/page?pageNo=1&pageSize=5','ai':'/ai1/agent/simple-list?status=0','report':'/report/go-view/project/my-page?pageNo=1&pageSize=5'}
for code,c in clients.items():
    for target,path in paths.items():
        result=c(path,raw=True)
        check(code+' direct access to '+target, (result['code']==0)==(code==target))

report=clients['report'];title='C企业独立数据大屏（演示）'
existing=report('/report/go-view/project/my-page?pageNo=1&pageSize=100')['list'];project=next((p for p in existing if p['name']==title),None)
pid=project['id'] if project else report('/report/go-view/project/create',{'name':title})
check('report tenant can persist its own project',report('/report/go-view/project/get?id='+str(pid))['name']==title)
foreign=admin('/report/go-view/project/get?id='+str(pid))
check('platform normal tenant cannot read foreign report by guessed id',foreign is None)
check('report tenant never receives raw shared-database SQL capability',report('/report/go-view/data/get-by-sql',{'sql':'SELECT 1'},raw=True)['code']!=0)
# Revoke on the existing role through a temporary change to this new demo package, then restore.
t=next(t for t in manifest['tenants'] if t['code']=='report');pack=admin('/system/tenant-package/get?id='+str(t['packageId']))
try:
    base=admin('/work/modules/plan',{'modules':[]})
    admin('/system/tenant-package/update',{**pack,'menuIds':base['menuIds']},method='PUT')
    check('package revocation immediately blocks existing token',report(paths['report'],raw=True)['code']!=0)
finally:
    admin('/system/tenant-package/update',pack,method='PUT')
check('restoring native package restores access without issuing a new token',report(paths['report'],raw=True)['code']==0)
(ROOT/'.runtime/module-tenants-verification.json').write_text(json.dumps({'checks':checks,'reportProjectId':pid},ensure_ascii=False,indent=2),'utf8')
print('PASS',len(checks),'tenant module checks')
