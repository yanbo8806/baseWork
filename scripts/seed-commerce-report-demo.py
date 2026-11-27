"""Idempotent local demonstrations. Keep all existing user edits, passwords and inventory."""
import bcrypt
import json
import secrets
import sys
from work_api import Api, ROOT, sql, quote
from mall_catalog import PRODUCTS, CATEGORIES
from importlib.util import spec_from_file_location, module_from_spec

sys.stdout.reconfigure(encoding='utf-8')

def client_for(entry):
    client = Api.__new__(Api)
    client.base = 'http://127.0.0.1:8080/admin-api'
    client.headers = {'Content-Type': 'application/json', 'tenant-id': str(entry['id'])}
    login = client('/system/auth/login', {'username': entry['username'], 'password': entry['password']})
    client.headers['Authorization'] = 'Bearer ' + login['accessToken']
    client.user = login['userId']
    return client

def all_rows(client, path):
    output = []
    for page in range(1, 1001):
        response = client(path + ('&' if '?' in path else '?') + f'pageNo={page}&pageSize=100')
        if isinstance(response, list): return response
        output.extend(response['list'])
        if len(output) >= response['total'] or not response['list']: return output
    raise RuntimeError('Unexpectedly large demo query: ' + path)

def ensure(client, path, data, list_path=None, key='name', extra_match=None):
    rows = all_rows(client, list_path or path + '/page')
    old = next((row for row in rows if row.get(key) == data[key] and (extra_match is None or extra_match(row))), None)
    return (old['id'], False) if old else (client(path + '/create', data), True)

def commerce(client, tenant, label, saved):
    old = next((x for x in saved['tenants'] if x['tenantId'] == tenant), None)
    if not old:
        old = {'tenantId': tenant, 'label': label, 'mobile': '138' + f'{tenant:08d}', 'password': 'D' + secrets.token_hex(6)}
        saved['tenants'].append(old)
        persist(saved)
    # Native member admin API has no create method. Only insert our reserved demo account if absent.
    member = sql(f"SELECT id FROM member_user WHERE tenant_id={tenant} AND mobile={quote(old['mobile'])} AND deleted=0;").strip()
    if not member:
        hashed = bcrypt.hashpw(old['password'].encode(), bcrypt.gensalt()).decode()
        sql(f"INSERT INTO member_user(mobile,password,status,nickname,name,avatar,register_terminal,register_ip,point,experience,sex,mark,tenant_id,creator,updater) VALUES ({quote(old['mobile'])},{quote(hashed)},0,{quote(label+'体验会员')},'演示会员','/branding/assets/work-logo.svg',20,'127.0.0.1',0,0,0,'Work本机商城演示账号，无真实交易',{tenant},'work-demo','work-demo');")
    member_client = Api.__new__(Api)
    member_client.base = 'http://127.0.0.1:8080/app-api'
    member_client.headers = {'Content-Type': 'application/json', 'tenant-id': str(tenant), 'terminal': '20'}
    login = member_client('/member/auth/login', {'mobile': old['mobile'], 'password': old['password']})
    old['memberId'] = login['userId']
    if not client('/member/config/get'):
        client('/member/config/save', {'pointTradeDeductEnable': False, 'pointTradeDeductUnitPrice': 100, 'pointTradeDeductMaxPrice': 0, 'pointTradeGivePoint': 0}, method='PUT')
    if not client('/trade/config/get'):
        client('/trade/config/save', {
            'afterSaleRefundReasons': ['演示取消，不发生实际退款'], 'afterSaleReturnReasons': ['演示退货流程'],
            'deliveryExpressFreeEnabled': True, 'deliveryExpressFreePrice': 0, 'deliveryPickUpEnabled': True,
            'brokerageEnabled': False, 'brokerageEnabledCondition': 1, 'brokerageBindMode': 1,
            'brokeragePosterUrls': [], 'brokerageFirstPercent': 0, 'brokerageSecondPercent': 0,
            'brokerageWithdrawMinPrice': 0, 'brokerageWithdrawFeePercent': 0, 'brokerageFrozenDays': 0, 'brokerageWithdrawTypes': [2]
        }, method='PUT')
    ensure(client, '/pay/app', {'appKey': 'mall', 'name': label+'商城演示（未接支付渠道）', 'status': 0,
           'remark': '仅生成待支付单，不启用支付渠道、不调用真实收款',
           'orderNotifyUrl': 'http://api:48080/app-api/trade/order/update-paid',
           'refundNotifyUrl': 'http://api:48080/app-api/trade/after-sale/update-refunded'}, key='appKey')
    store, _ = ensure(client, '/trade/delivery/pick-up-store', {
        'name': label+'精选自提体验店', 'introduction': '仅供本机演示，非真实营业场所', 'phone': old['mobile'],
        'areaId': 110101, 'detailAddress': '虚构园区 A 座一层演示区（不实际营业）', 'logo': '/branding/assets/work-logo.svg',
        'openingTime': '09:00', 'closingTime': '18:00', 'latitude': 39.90, 'longitude': 116.40, 'status': 0
    })
    parent, _ = ensure(client, '/product/category', {'name': 'Work精选', 'parentId': 0, 'picUrl': '/branding/assets/mall/hero.svg', 'sort': 0, 'status': 0}, '/product/category/list')
    brand, _ = ensure(client, '/product/brand', {'name': label+'精选', 'picUrl': '/branding/assets/work-logo.svg', 'status': 0, 'sort': 1, 'description': '虚构演示品牌'})
    kinds = []
    for index, (name, _) in enumerate(CATEGORIES):
        image = '/branding/assets/mall/' + PRODUCTS[index*4][0] + '-0.svg'
        id, _ = ensure(client, '/product/category', {'name': name, 'parentId': parent, 'picUrl': image, 'sort': index, 'status': 0}, '/product/category/list', extra_match=lambda row: row['parentId'] == parent)
        kinds.append(id)
    prop, _ = ensure(client, '/product/property', {'name': '演示款式', 'remark': '两种虚构规格用于展示 SKU 选择'})
    values = [ensure(client, '/product/property/value', {'propertyId': prop, 'name': name, 'remark': '虚构规格'}, f'/product/property/value/page?propertyId={prop}')[0] for name in ['标准款', '礼盒款']]
    ids = []
    for index, (code, name, category, price, introduction, specification) in enumerate(PRODUCTS):
        picture = '/branding/assets/mall/' + code + '-0.svg'
        slides = [picture, '/branding/assets/mall/' + code + '-1.svg']
        data = {'name': name, 'keyword': 'WORK-DEMO-'+code, 'introduction': introduction,
                'description': f'<p>{introduction}</p><p>{specification}</p><p>标准款与礼盒款可选；以页面所选规格价格为准。</p><p>此商品为虚构演示，图片是原创产品示意插画，不是实物照片，不接受真实支付，不实际发货。</p>',
                'categoryId': kinds[category], 'brandId': brand, 'picUrl': picture, 'sliderPicUrls': slides,
                'sort': 100-index, 'specType': True, 'deliveryTypes': [2], 'giveIntegral': 0,
                'subCommissionType': False, 'virtualSalesCount': 0,
                'skus': [{'name': sku_name, 'price': price+v*3000, 'marketPrice': price+v*3000+5000,
                          'costPrice': price//2, 'picUrl': slides[v], 'stock': 60+index*3-v*20,
                          'weight': 0.5, 'volume': 0.01, 'firstBrokeragePrice': 0, 'secondBrokeragePrice': 0,
                          'properties': [{'propertyId': prop, 'propertyName': '演示款式', 'valueId': values[v], 'valueName': sku_name}]}
                         for v, sku_name in enumerate(['标准款', '礼盒款'])]}
        id, created = ensure(client, '/product/spu', data, key='keyword')
        if created: client('/product/spu/update-status', {'id': id, 'status': 1}, method='PUT')
        ids.append(id)
    old.update({'productIds': ids, 'categoryIds': kinds, 'pickUpStoreId': store, 'url': f'http://localhost:8080/mall/?tenantId={tenant}'})
    persist(saved)
    print(f'Mall tenant {tenant}: {len(ids)} products, 48 SKUs, member and pickup store ready.', flush=True)

def persist(saved):
    (ROOT/'.runtime/mall-demo.json').write_text(json.dumps(saved, ensure_ascii=False, indent=2), 'utf8')

def reports(client, tenant):
    spec = spec_from_file_location('report_templates', ROOT/'scripts/build-report-templates.py')
    module = module_from_spec(spec); spec.loader.exec_module(module)
    existing = all_rows(client, '/report/go-view/project/my-page')
    for key, name in [('operations', '企业经营总览'), ('mall', '商城运营分析'), ('iot', '园区设备监测')]:
        for template in [False, True]:
            name_full = name + ('（示例模板）' if template else '（丰富演示）')
            old = next((p for p in existing if p['name'] == name_full), None)
            if old: continue
            design = module.design(key)
            if key == 'operations' and not template: design['workReportData'] = module.records()
            id = client('/report/go-view/project/create', {'name': name_full, 'picUrl': f'/go-view/templates/{key}.svg'})
            client('/report/go-view/project/update', {'id': id, 'content': json.dumps(design, ensure_ascii=False), 'status': 0,
                   'remark': ('work:template:' if template else '')+'虚构示例数据；企业独立保存'}, method='PUT')
    # Repair missing defaults without overwriting user's designs or screenshot choices.
    for project in existing:
        update = {'id': project['id']}
        if not project.get('picUrl'): update['picUrl'] = '/go-view/templates/operations.svg'
        try:
            content = json.loads(project.get('content') or '{}')
            config = content.get('requestGlobalConfig')
            if isinstance(config, dict) and 'requestDataPond' not in config:
                config['requestDataPond'] = []; update['content'] = json.dumps(content, ensure_ascii=False)
        except ValueError: pass
        if len(update) > 1: client('/report/go-view/project/update', update, method='PUT')
    print(f'Report tenant {tenant}: templates, dashboard examples and detail dataset ready.', flush=True)

def main():
    platform = Api()
    entries = json.loads((ROOT/'.runtime/module-tenants.json').read_text('utf8'))['tenants']
    # Extend only the demonstration packages by the new in-module menu entries.
    for entry in entries:
        additions = [970100, 970101, 970102] if entry['code'] == 'report' else [970103] if entry['code'] == 'mall' else []
        if not additions: continue
        package = platform('/system/tenant-package/get?id='+str(entry['packageId']))
        ids = set(package['menuIds'])
        if not set(additions).issubset(ids):
            platform('/system/tenant-package/update', {**package, 'menuIds': sorted(ids.union(additions))}, method='PUT')
    file = ROOT/'.runtime/mall-demo.json'
    saved = json.loads(file.read_text('utf8')) if file.exists() else {'tenants': []}
    commerce(platform, 1, '平台', saved)
    mall = next(entry for entry in entries if entry['code'] == 'mall')
    commerce(client_for(mall), mall['id'], 'A企业', saved)
    reports(platform, 1)
    screen = next(entry for entry in entries if entry['code'] == 'report')
    reports(client_for(screen), screen['id'])
    print('Credentials saved only to .runtime/mall-demo.json; no payment submitted.')

if __name__ == '__main__': main()
