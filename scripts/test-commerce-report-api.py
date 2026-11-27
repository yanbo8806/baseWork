"""Local integration tests: native checkout, no payment, cross-tenant isolation."""
import json
import sys
from work_api import Api, ROOT
from importlib.util import spec_from_file_location, module_from_spec
sys.stdout.reconfigure(encoding='utf-8')
spec = spec_from_file_location('seed_demo', ROOT/'scripts/seed-commerce-report-demo.py')
seed = module_from_spec(spec); spec.loader.exec_module(seed)
checks = []

def check(name, condition):
    if not condition: raise AssertionError(name)
    checks.append(name); print('PASS', name, flush=True)

def app_client(entry):
    client = Api.__new__(Api); client.base = 'http://127.0.0.1:8080/app-api'
    client.headers = {'Content-Type': 'application/json', 'tenant-id': str(entry['tenantId']), 'terminal': '20'}
    login = client('/member/auth/login', {'mobile': entry['mobile'], 'password': entry['password']})
    client.headers['Authorization'] = 'Bearer ' + login['accessToken']
    return client

entries = json.loads((ROOT/'.runtime/mall-demo.json').read_text('utf8'))['tenants']
tenants = json.loads((ROOT/'.runtime/module-tenants.json').read_text('utf8'))['tenants']
platform = Api()
clients = []
for entry in entries:
    tenant = entry['tenantId']; client = app_client(entry); clients.append(client)
    admin = platform if tenant == 1 else seed.client_for(next(t for t in tenants if t['id'] == tenant))
    products = client('/product/spu/page?pageNo=1&pageSize=100')
    check(f'{tenant}: catalog has at least 24 on-sale products', products['total'] >= 24)
    # Demo products can legitimately be unpublished by the presenter after seeding.
    # Select a currently purchasable item instead of resetting the user's product state.
    selected = None
    for candidate in products['list']:
        value = client('/product/spu/get-detail?id='+str(candidate['id']))
        if len(value.get('skus', [])) == 2 and min(s['stock'] for s in value['skus']) >= 2 and len({s['price'] for s in value['skus']}) == 2:
            selected = value
            break
    if selected is None: raise AssertionError('No currently on-sale two-spec product with stock for checkout verification')
    check(f'{tenant}: two independently priced SKUs', len(selected['skus']) == 2 and len(set(s['price'] for s in selected['skus'])) == 2)
    sku = selected['skus'][0]; stock = sku['stock']
    checkout = {'items': [{'skuId': sku['id'], 'count': 2}], 'pointStatus': False, 'deliveryType': 2,
                'pickUpStoreId': entry['pickUpStoreId'], 'receiverName': '接口验收演示会员', 'receiverMobile': entry['mobile']}
    from urllib.parse import urlencode
    params = {'items[0].skuId': sku['id'], 'items[0].count': 2, 'pointStatus': 'false', 'deliveryType': 2, 'pickUpStoreId': entry['pickUpStoreId']}
    settled = client('/trade/order/settlement?'+urlencode(params))
    check(f'{tenant}: server settlement equals SKU price times quantity', settled['price']['payPrice'] == sku['price'] * 2)
    created = client('/trade/order/create', {**checkout, 'remark': 'API验收演示订单-自动取消-不付款'})
    detail = client('/trade/order/get-detail?id='+str(created['id']))
    check(f'{tenant}: native order created unpaid', detail['status'] == 0 and not detail['payStatus'])
    backend = admin('/trade/order/get-detail?id='+str(created['id']))
    check(f'{tenant}: same order visible in management backend', backend['no'] == detail['no'] and backend['payPrice'] == settled['price']['payPrice'])
    current = client('/product/spu/get-detail?id='+str(selected['id']))
    check(f'{tenant}: inventory deducted by native order service', next(s for s in current['skus'] if s['id'] == sku['id'])['stock'] == stock - 2)
    client('/trade/order/cancel?id='+str(created['id']), method='DELETE')
    current = client('/product/spu/get-detail?id='+str(selected['id']))
    check(f'{tenant}: cancel restores the original inventory', next(s for s in current['skus'] if s['id'] == sku['id'])['stock'] == stock)
    foreign_id = next(e for e in entries if e['tenantId'] != tenant)['productIds'][0]
    forbidden = client('/product/spu/get-detail?id='+str(foreign_id), raw=True)
    check(f'{tenant}: cannot read another tenant product', forbidden.get('code') != 0)
    public = Api.__new__(Api); public.base = client.base; public.headers = {'tenant-id': str(tenant)}
    check(f'{tenant}: cart requires member authentication', public('/trade/cart/list', raw=True).get('code') == 401)
    item = client('/product/spu/get-detail?id='+str(selected['id']))['skus'][0]
    bad = client('/trade/order/create', {**checkout, 'items':[{'skuId':item['id'],'count':item['stock']+1}]}, raw=True)
    check(f'{tenant}: excessive quantity cannot bypass inventory checks', bad.get('code') != 0)
    existing = seed.all_rows(admin, '/report/go-view/project/my-page') if tenant == 1 else []
    if existing:
        reports = [p for p in existing if 'workReportData' in (p.get('content') or '')]
        check('report dataset persisted in tenant-owned project', len(reports) >= 1 and len(json.loads(reports[0]['content'])['workReportData']) == 24)
other = seed.client_for(next(t for t in tenants if t['code'] == 'report'))
report = next(p for p in seed.all_rows(platform, '/report/go-view/project/my-page') if 'workReportData' in (p.get('content') or ''))
check('report tenant cannot read platform report', other('/report/go-view/project/get?id='+str(report['id'])) is None)
(ROOT/'.runtime/commerce-report-api.json').write_text(json.dumps({'checks':checks}, ensure_ascii=False, indent=2), 'utf8')
print('All checks passed. Test orders cancelled; no payment submitted.')
