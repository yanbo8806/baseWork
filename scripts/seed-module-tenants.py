"""Create A/B/C capability tenants with native packages; preserve their subsequent edits."""
import json
import secrets
import sys
from work_api import Api, ROOT

api = Api()
sys.stdout.reconfigure(encoding='utf-8')
file = ROOT / '.runtime/module-tenants.json'
saved = json.loads(file.read_text('utf8')) if file.exists() else {'tenants': []}
specs = [
    {'code': 'mall', 'name': 'A企业（商城演示）', 'username': 'malladmin', 'brand': 'A企业商城工作台', 'modules': ['mall'], 'color': '#ea580c', 'logo': '/branding/assets/work-logo.svg'},
    {'code': 'ai', 'name': 'B企业（AI演示）', 'username': 'aiadmin', 'brand': 'B企业智能工作台', 'modules': ['ai1', 'ai'], 'color': '#7c3aed', 'logo': '/branding/assets/aurora-logo.svg'},
    {'code': 'report', 'name': 'C企业（大屏演示）', 'username': 'screenadmin', 'brand': 'C企业数据工作台', 'modules': ['report'], 'color': '#0284c7', 'logo': '/branding/assets/qinghe-logo.svg'}
]


def save():
    file.write_text(json.dumps(saved, ensure_ascii=False, indent=2), 'utf8')


for spec in specs:
    plan = api('/work/modules/plan', {'modules': spec['modules']})
    name = spec['name'] + '套餐'
    package = next((p for p in api('/system/tenant-package/page?pageNo=1&pageSize=100')['list'] if p['name'] == name), None)
    pid = package['id'] if package else api('/system/tenant-package/create', {'name': name, 'status': 0, 'remark': '按模块裁剪演示：' + '、'.join(plan['modules']), 'menuIds': plan['menuIds']})
    entry = next((e for e in saved['tenants'] if e['code'] == spec['code']), None)
    tenant = next((t for t in api('/system/tenant/page?pageNo=1&pageSize=100')['list'] if t['name'] == spec['name']), None)
    if not entry:
        if tenant:
            raise RuntimeError('Existing tenant found without local credentials; do not reset: ' + spec['name'])
        entry = {**spec, 'password': secrets.token_urlsafe(10), 'packageId': pid}
        saved['tenants'].append(entry)
        save()
    if not tenant:
        if len(entry['password']) > 16:
            entry['password'] = secrets.token_urlsafe(10)
            save()
        entry['id'] = api('/system/tenant/create', {'name': spec['name'], 'contactName': spec['brand'] + '管理员', 'contactMobile': '', 'status': 0, 'websites': [], 'packageId': pid, 'expireTime': '2099-12-31 23:59:59', 'accountCount': 30, 'username': entry['username'], 'password': entry['password']})
        save()
    else:
        entry['id'] = tenant['id']
    current = api('/work/brand/tenant/' + str(entry['id']))
    if not entry.get('brandSeeded') and not current['customized']:
        data = {**current, 'id': 'module-' + spec['code'], 'name': spec['brand'], 'shortName': spec['name'][0] + '企业', 'company': spec['name'], 'loginTitle': '登录' + spec['brand'], 'tagline': '专属能力，按需开通', 'description': '基座按模块裁剪 · 虚构演示企业', 'primaryColor': spec['color'], 'logoUrl': spec['logo'], 'faviconUrl': spec['logo'], 'avatarUrl': spec['logo'], 'copyright': spec['name']}
        api('/work/brand/tenant/' + str(entry['id']), data, method='PUT')
        entry['brandSeeded'] = True
    client = Api.__new__(Api)
    client.base = api.base
    client.headers = {'Content-Type': 'application/json', 'tenant-id': str(entry['id'])}
    login = client('/system/auth/login', {'username': entry['username'], 'password': entry['password']})
    client.headers['Authorization'] = 'Bearer ' + login['accessToken']
    entry['userId'] = login['userId']
    entry['modulesOpened'] = [m['code'] for m in client('/work/modules/current')['modules']]
    save()
    print('Ready', spec['name'], 'tenant', entry['id'], 'modules', ','.join(entry['modulesOpened']), flush=True)
print('Credentials saved only in .runtime/module-tenants.json')
