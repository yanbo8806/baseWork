"""Read-only subscription checks against current tenant packages, preserving presenter changes."""
import json
import sys
from work_api import Api, ROOT
sys.stdout.reconfigure(encoding='utf8')
admin = Api()
catalog = json.loads((ROOT/'deploy/modules.json').read_text('utf8'))['modules']
checks = []
paths = {'mall':'/product/spu/page?pageNo=1&pageSize=1', 'ai1':'/ai1/agent/simple-list?status=0',
         'report':'/report/go-view/project/my-page?pageNo=1&pageSize=1', 'iot':'/iot/product/page?pageNo=1&pageSize=1',
         'crm':'/crm/customer/page?pageNo=1&pageSize=1'}
for entry in json.loads((ROOT/'.runtime/module-tenants.json').read_text('utf8'))['tenants']:
    tenant = admin('/system/tenant/get?id='+str(entry['id']))
    package = admin('/system/tenant-package/get?id='+str(tenant['packageId']))
    expected = {m['code'] for m in catalog if any(i in package['menuIds'] for i in m['roots'])}
    client = Api.__new__(Api); client.base = admin.base
    client.headers = {'Content-Type':'application/json','tenant-id':str(entry['id'])}
    token = client('/system/auth/login', {'username':entry['username'],'password':entry['password']})
    client.headers['Authorization'] = 'Bearer '+token['accessToken']
    actual = {m['code'] for m in client('/work/modules/current')['modules']}
    assert actual == expected, 'Current administrator modules differ from actual package'
    checks.append({'tenant':entry['id'],'check':'current modules match current package','modules':sorted(actual)})
    for module, endpoint in paths.items():
        result = client(endpoint, raw=True)
        assert (result['code'] == 0) == (module in expected), (entry['id'], module, result['code'])
        checks.append({'tenant':entry['id'],'check':'direct module access','module':module,'allowed':module in expected})
    assert client('/work/modules/catalog', raw=True)['code'] != 0
    checks.append({'tenant':entry['id'],'check':'platform package management denied'})
    client.headers['tenant-id'] = '1'
    assert client('/system/auth/get-permission-info', raw=True)['code'] != 0
    checks.append({'tenant':entry['id'],'check':'forged platform tenant header denied'})
(ROOT/'.runtime/current-tenant-boundaries.json').write_text(json.dumps({'checks':checks},ensure_ascii=False,indent=2),'utf8')
print('PASS', len(checks), 'current-package and tenant boundaries; no configuration writes')
