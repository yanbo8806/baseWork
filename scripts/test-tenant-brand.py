"""Check native tenant branding, login routing and business isolation against running services."""
import json
import urllib.parse
import urllib.request
from work_api import Api, ROOT

admin=Api(); demo=Api('demo')
manifest=json.loads((ROOT/'.runtime/tenant-demo.json').read_text('utf8'))
checks=[]
def check(name,condition=True):
    assert condition,name
    checks.append(name);print('PASS',name,flush=True)
def login(entry):
    result=Api.__new__(Api);result.base=admin.base;result.headers={'Content-Type':'application/json','tenant-id':str(entry['id'])}
    token=result('/system/auth/login',{'username':entry['username'],'password':entry['password']})
    result.headers['Authorization']='Bearer '+token['accessToken'];result.user=token['userId'];return result
def public(**query):
    r=urllib.request.urlopen(admin.base+'/work/brand/public?'+urllib.parse.urlencode(query),timeout=25)
    assert r.headers.get('Cache-Control')=='no-store'
    body=json.load(r);assert body['code']==0;return body['data']

a,b=manifest['tenants'];aa,bb=login(a),login(b)
default=admin('/work/brand/public')
original_a=aa('/work/brand/current');original_b=bb('/work/brand/current')
a.update(platform=original_a['name'],logo=original_a['logoUrl'])
b.update(platform=original_b['name'],logo=original_b['logoUrl'])
for entry,client,current in [(a,aa,original_a),(b,bb,original_b)]:
    check(entry['slug']+' independent name/logo', current['name']==entry['platform'] and current['logoUrl']==entry['logo'])
    check(entry['slug']+' login link routing',public(tenantName=entry['name'])['name']==entry['platform'])
    check(entry['slug']+' public ID routing',public(tenantId=entry['id'])['tenantId']==entry['id'])
    check(entry['slug']+' can manage own brand',client('/work/brand/tenant/'+str(entry['id']))['customized'])
    permissions=client('/system/auth/get-permission-info')['permissions']
    check(entry['slug']+' has brand permission without platform tenant permission','work:brand:manage' in permissions and 'system:tenant:update' not in permissions)
    customers=client('/crm/customer/page?pageNo=1&pageSize=100')['list']
    check(entry['slug']+' sees only its own customers',{c['name'] for c in customers}==set(entry['customers']))
    check(entry['slug']+' dashboard scope',client('/work/dashboard')['customers']==len(entry['customers']))
    check(entry['slug']+' H5 scope',client('/work/mobile/customers')['total']==len(entry['customers']))

check('tenant A cannot read management configuration of B',aa('/work/brand/tenant/'+str(b['id']),raw=True)['code']==403)
check('tenant A cannot update B',aa('/work/brand/tenant/'+str(b['id']),original_b,method='PUT',raw=True)['code']==403)
check('tenant A cannot alter platform default',aa('/work/brand',default,method='PUT',raw=True)['code']==403)
check('business account cannot edit branding',demo('/work/brand/tenant/1',default,method='PUT',raw=True)['code']==403)
check('foreign customer cannot be read',aa('/work/mobile/customers/'+str(b['customerIds'][0]),raw=True)['code']!=0)
aa.headers['visit-tenant-id']=str(b['id'])
check('tenant admin cannot use platform visit bypass',aa('/work/brand/current',raw=True)['code']==403)
del aa.headers['visit-tenant-id']
aa.headers['tenant-id']=str(b['id'])
check('tenant header spoof rejected',aa('/work/brand/current',raw=True)['code']==403)
aa.headers['tenant-id']=str(a['id'])
admin.headers['visit-tenant-id']=str(a['id'])
check('platform visit shows selected brand',admin('/work/brand/current')['name']==a['platform'])
check('platform admin retains real-identity branding authority while visiting',admin('/work/brand/tenant/'+str(b['id']))['name']==b['platform'])
del admin.headers['visit-tenant-id']

try:
    changed=aa('/work/brand/tenant/'+str(a['id']),{**original_a,'name':a['platform']+'验证','primaryColor':'#0891b2'},method='PUT')
    check('tenant admin save visible on public login',public(tenantName=a['name'])['name']==a['platform']+'验证')
    check('save does not alter another tenant',bb('/work/brand/current')['name']==original_b['name'])
    check('save does not alter platform default',admin('/work/brand/public')['name']==default['name'])
    check('stale revision rejected',aa('/work/brand/tenant/'+str(a['id']),original_a,method='PUT',raw=True)['code']==409)
    check('unsafe image URL rejected',aa('/work/brand/tenant/'+str(a['id']),{**changed,'logoUrl':'https://external.invalid/logo.png'},method='PUT',raw=True)['code']==400)
    inherited=aa('/work/brand/tenant/'+str(a['id'])+'?revision='+str(changed['revision']),method='DELETE')
    check('restore platform default',not inherited['customized'] and inherited['name']==default['name'])
finally:
    current=aa('/work/brand/tenant/'+str(a['id']))
    aa('/work/brand/tenant/'+str(a['id']),{**original_a,'revision':current['revision']},method='PUT')

config=admin('/infra/config/page?pageNo=1&pageSize=100')['list']
check('configuration names restored',all(next(c for c in config if c['id']==key)['name']==value for key,value in {25:'EAM 备件入库业务编号',26:'EAM 耗材入库业务编号',35:'EAM 资产转移业务编号'}.items()))
check('configuration encoding clean',all(not any(s in json.dumps(c,ensure_ascii=False) for s in ['èµ','å¤','ç¼','\ufffd']) for c in config))
(ROOT/'.runtime/tenant-brand-verification.json').write_text(json.dumps({'checks':checks,'tenants':[{'id':a['id'],'name':a['name']},{'id':b['id'],'name':b['name']}]},ensure_ascii=False,indent=2),'utf8')
print('PASS',len(checks),'tenant brand and encoding checks')
