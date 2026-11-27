"""Read/write only the dedicated standalone QA installation; no SaaS writes."""
import argparse
import hashlib
import importlib.util
import json
import secrets
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser()
parser.add_argument('--instance',default=str(ROOT/'.runtime/standalone/customers/qa1'))
parser.add_argument('--phase',choices=['before','after'],default='before')
args=parser.parse_args()
folder=Path(args.instance).resolve()
state=json.loads((folder/'installation.json').read_text('utf8'))
assert state['mode']=='standalone' and state['company'].startswith('普通版独立验收')
output=ROOT/'.runtime/standalone'
auth_file=output/'acceptance-account.json'
bootstrap=json.loads((folder/'bootstrap-admin.json').read_text('utf8'))
account=json.loads(auth_file.read_text('utf8')) if auth_file.exists() else {'username':bootstrap['username'],'password':bootstrap['password']}
base='http://127.0.0.1:'+str(state['port'])+'/admin-api'
token=None
checks=[]
def call(path,data=None,method=None,headers=None,raw=False):
    h={'Content-Type':'application/json'}
    if token:h['Authorization']='Bearer '+token
    if headers:h.update(headers)
    request=urllib.request.Request(base+path,headers=h,method=method,data=None if data is None else json.dumps(data,ensure_ascii=False).encode('utf8'))
    try:response=urllib.request.urlopen(request,timeout=35)
    except urllib.error.HTTPError as error:response=error
    value=json.load(response)
    if raw:return value
    assert value.get('code')==0, path+': '+str(value.get('code'))+' '+str(value.get('msg'))
    return value['data']
def check(label,ok):
    assert ok,label
    checks.append(label);print('PASS',label,flush=True)
check('Runtime reports standalone without administrator secrets',call('/work/deployment')=={'mode':'standalone','tenantId':state['tenantId']})
check('Readiness requires completed application startup',call('/work/deployment/ready')=='UP')
login=call('/system/auth/login',{'username':account['username'],'password':account['password']})
token=login['accessToken']
check('Login works without caller-selected tenant',login['userId']==state['tenantId'])
info=call('/system/auth/get-permission-info')
check('Customer administrator is not platform super admin','tenant_admin' in info['roles'] and 'super_admin' not in info['roles'])
check('Customer receives only configured module entitlements',{v['code'] for v in call('/work/modules/current')['modules']}==set(state['modules']))
for path,method,data in [('/system/tenant/page?pageNo=1&pageSize=5','GET',None),('/system/tenant/create','POST',{}),('/system/tenant-package/create','POST',{}),('/work/modules/plan','POST',{'modules':['mall']}),('/system/menu/create','POST',{}),('/system/tenant/simple-list','GET',None)]:
    check('SaaS management denied: '+path,call(path,data,method,raw=True)['code']==403)
for header in [{'tenant-id':'1'},{'visit-tenant-id':'1'},{'tenant-id':'10001','visit-tenant-id':'10001'}]:
    check('Forged tenant/visit header denied '+','.join(header),call('/work/screen-instances',headers=header,raw=True)['code']==403)
check('Foreign brand selector denied',call('/work/brand/public?tenantId=1',raw=True)['code']==403)
check('Unselected module API remains blocked',call('/product/spu/page?pageNo=1&pageSize=1',raw=True)['code']==403)
check('Existing CRM and ERP endpoints work with fixed tenant',call('/crm/customer/page?pageNo=1&pageSize=1')['total']==0 and call('/erp/sale-order/page?pageNo=1&pageSize=1')['total']==0)
baseline_file=output/'upgrade-baseline.json'
if args.phase=='before':
    check('Fresh customer has no copied dashboard data',call('/work/screen-instances')==[])
    check('Fresh customer has one administrator, no demo accounts',call('/system/user/page?pageNo=1&pageSize=100')['total']==1)
    metrics={key:None for key in 'broadbandUsersWan,broadbandChange,enterpriseLines,enterpriseChange,oltDevices,onlineRate,openedToday,faultsToday,faultChange,satisfaction,satisfactionChange,ponUtilization,opticalIssues,offlineOnu,repairTimeliness,coreRooms,keyCustomers,slaRate,lineAlarms,monthlyTarget,accepted,confirmed,implemented,received,assigned,processing,closed,overdue,responseMinutes,repairHours'.split(',')}
    metrics['oltDevices']=137;metrics['onlineRate']=99.8
    payload={'schema':'work.telecom-screen.v1','meta':{'title':'普通版升级保留验证','subtitle':'独立客户数据','dataLabel':'测试数据 · 非生产','updatedAt':'2026-11-08T12:00:00+08:00'},'metrics':metrics,'qualityTrend':[{'date':'11.08','value':19}],'issues':[],'vipCustomers':[]}
    instance=call('/work/screen-instances',{'name':'升级不丢数据验证','dataKind':'customer','payload':payload})
    brand=call('/work/brand/current');brand['name']='客户自定义品牌';brand['tagline']='升级不得覆盖此内容'
    brand=call('/work/brand/tenant/'+str(state['tenantId']),brand,'PUT')
    if account['password']==bootstrap['password']:
        new=secrets.token_urlsafe(10)
        call('/system/user/profile/update-password',{'oldPassword':account['password'],'newPassword':new},'PUT')
        account['password']=new;auth_file.write_text(json.dumps(account), 'utf8')
    role_id=call('/system/role/create',{'name':'升级保留只读角色','code':'upgrade_viewer','sort':10,'status':0})
    call('/system/permission/assign-role-menu',{'roleId':role_id,'menuIds':[971000,971001,971007]})
    baseline={'instanceId':instance['id'],'payload':instance['payload'],'revision':instance['revision'],'brand':brand,'roleId':role_id,'roleMenus':[971000,971001,971007]}
    baseline_file.write_text(json.dumps(baseline,ensure_ascii=False,indent=2),'utf8')
    check('Customer data and branding persisted before upgrade',call('/work/screen-instances/'+instance['id'])['payload']['metrics']['oltDevices']==137)
else:
    baseline=json.loads(baseline_file.read_text('utf8'))
    instance=call('/work/screen-instances/'+baseline['instanceId'])
    check('Business payload and optimistic revision survive release upgrade',instance['payload']==baseline['payload'] and instance['revision']==baseline['revision'])
    brand=call('/work/brand/current')
    check('Customer brand and its revision survive upgrade',all(brand[key]==baseline['brand'][key] for key in ['name','tagline','revision']))
    check('Customer-modified administrator password survives upgrade',account['password']!=bootstrap['password'])
    check('Custom employee role is not expanded by module upgrades',set(call('/system/permission/list-role-menus?roleId='+str(baseline['roleId'])))==set(baseline['roleMenus']))
    old=call('/system/auth/login',{'username':bootstrap['username'],'password':bootstrap['password']},raw=True)
    check('Upgrade does not restore the initial password',old['code']!=0)
    check('Upgrade does not enable newly unselected modules',call('/work/modules/current')['platform'] is False)
(output/('api-'+args.phase+'.json')).write_text(json.dumps({'checks':checks,'phase':args.phase,'version':state['version'],'origin':base},ensure_ascii=False,indent=2),'utf8')
print('Verified',len(checks),'standalone checks.')
