"""Create two fictional tenants through native APIs; preserve credentials and user edits on rerun."""
import json
import secrets
from work_api import Api, ROOT

api=Api()
path=ROOT/'.runtime/tenant-demo.json'
saved=json.loads(path.read_text('utf8')) if path.exists() else {'tenants':[]}
menus=api('/system/menu/list')
by_id={m['id']:m for m in menus}
include={1,910001,910003,920300,920301}
for m in menus:
    permission=m.get('permission') or ''
    if permission.startswith(('crm:','erp:','system:user:','system:dept:','system:post:','system:role:')):
        include.add(m['id'])
for mid in list(include):
    current=by_id.get(mid)
    while current and current.get('parentId'):
        include.add(current['parentId'])
        current=by_id.get(current['parentId'])
package_name='企业品牌与经营演示套餐'
packages=api('/system/tenant-package/page?pageNo=1&pageSize=100')['list']
package=next((p for p in packages if p['name']==package_name),None)
pid=package['id'] if package else api('/system/tenant-package/create',{'name':package_name,'status':0,'remark':'虚构演示：租户独立品牌、人员与客户业务；不授予平台租户管理权限。','menuIds':sorted(include)})

specs=[
    {'slug':'xinghe','name':'星河科技（演示租户）','username':'xingheadmin','platform':'星河协同工作台','logo':'/branding/assets/aurora-logo.svg','color':'#0d9488','menu':'#123a37','tagline':'连接团队，协同每一步','customers':['星河专属客户一（演示）','星河专属客户二（演示）']},
    {'slug':'qinghe','name':'青禾制造（演示租户）','username':'qingheadmin','platform':'青禾智造工作台','logo':'/branding/assets/qinghe-logo.svg','color':'#d97706','menu':'#35281c','tagline':'让制造与经营高效协同','customers':['青禾专属客户（演示）']}
]
for spec in specs:
    entry=next((t for t in saved['tenants'] if t['slug']==spec['slug']),None)
    tenant=next((t for t in api('/system/tenant/page?pageNo=1&pageSize=100')['list'] if t['name']==spec['name']),None)
    if not entry:
        if tenant: raise RuntimeError('A tenant with this demo name already exists; do not reset its password.')
        entry={**spec,'password':secrets.token_urlsafe(10),'packageId':pid}
        saved['tenants'].append(entry)
        path.write_text(json.dumps(saved,ensure_ascii=False,indent=2),'utf8')
    if not tenant:
        tid=api('/system/tenant/create',{'name':spec['name'],'contactName':spec['platform']+'管理员','contactMobile':'','status':0,'websites':[],'packageId':pid,'expireTime':'2099-12-31 23:59:59','accountCount':30,'username':entry['username'],'password':entry['password']})
        entry['id']=tid
        path.write_text(json.dumps(saved,ensure_ascii=False,indent=2),'utf8')
    else:
        tid=tenant['id'];entry['id']=tid
    current=api('/work/brand/tenant/'+str(tid))
    if not current['customized'] and not entry.get('brandSeeded'):
        config={**current,'id':spec['slug'],'name':spec['platform'],'shortName':spec['platform'][:2],'company':spec['name'],'loginTitle':'登录'+spec['platform'],'tagline':spec['tagline'],'description':'独立企业品牌与业务空间 · 虚构演示租户','logoUrl':spec['logo'],'faviconUrl':spec['logo'],'avatarUrl':spec['logo'],'primaryColor':spec['color'],'menuBackgroundColor':spec['menu'],'copyright':spec['name'],'icons':{'ep:home-filled':'ep:office-building' if spec['slug']=='xinghe' else 'ep:goods'}}
        api('/work/brand/tenant/'+str(tid),config,method='PUT')
        entry['brandSeeded']=True
    if entry.get('completed'):
        print('Retained:',spec['name'],'tenant',tid,'; existing user settings preserved',flush=True)
        continue
    local=Api.__new__(Api)
    local.base=api.base
    local.headers={'Content-Type':'application/json','tenant-id':str(tid)}
    session=local('/system/auth/login',{'username':entry['username'],'password':entry['password']})
    local.headers['Authorization']='Bearer '+session['accessToken']
    local.user=session['userId'];entry['userId']=local.user
    departments=local('/system/dept/list')
    if not any(d['name']==spec['platform'] for d in departments):
        local('/system/dept/create',{'name':spec['platform'],'parentId':0,'sort':1,'status':0,'leaderUserId':local.user})
    customers=local('/crm/customer/page?pageNo=1&pageSize=100')['list']
    entry.setdefault('customerIds',[])
    for name in spec['customers']:
        customer=next((c for c in customers if c['name']==name),None)
        cid=customer['id'] if customer else local('/crm/customer/create',{'name':name,'ownerUserId':local.user,'level':2,'industryId':1,'source':1,'detailAddress':spec['name']+'虚构园区','remark':'用于验证不同租户的数据隔离，不是真实客户'})
        if cid not in entry['customerIds']:entry['customerIds'].append(cid)
    entry['completed']=True
    path.write_text(json.dumps(saved,ensure_ascii=False,indent=2),'utf8')
    print('Ready:',spec['name'],'tenant',tid,'; password retained in .runtime/tenant-demo.json',flush=True)
print('Two independent tenant brands and isolated customer examples ready')
