"""Product acceptance on dedicated QA tenants only; no existing customer package is changed."""
import json
import secrets
import sys
import time
from work_api import Api, ROOT

sys.stdout.reconfigure(encoding='utf-8')
admin = Api()
folder = ROOT / '.runtime/telecom-screen'
manifest = folder / 'product-test-accounts.json'
saved = json.loads(manifest.read_text('utf8')) if manifest.exists() else {'purpose': 'screen-product-qa', 'tenants': []}
assert saved['purpose'] == 'screen-product-qa'
checks = []
def check(label, condition):
    assert condition, label
    checks.append(label)
    print('PASS', label, flush=True)
def persist():
    manifest.write_text(json.dumps(saved, ensure_ascii=False, indent=2), 'utf8')
def login(entry, account=None):
    c = Api.__new__(Api); c.base = admin.base; c.headers = {'Content-Type': 'application/json', 'tenant-id': str(entry['id'])}
    a = account or entry
    auth = c('/system/auth/login', {'username': a['username'], 'password': a['password']})
    c.headers['Authorization'] = 'Bearer ' + auth['accessToken']; c.user = auth['userId']
    return c
def tenant_body(value, **changes):
    result = {key: value.get(key) for key in ['id', 'name', 'contactName', 'contactMobile', 'status', 'websites', 'packageId', 'expireTime', 'accountCount']}
    result.update(changes); return result

plan = admin('/work/modules/plan', {'modules': ['screen']})
check('Screen is a standalone package without report/CRM/IoT dependencies', plan['modules'] == ['screen'] and 971000 in plan['menuIds'] and 207 not in plan['menuIds'])
for suffix in ['A', 'B']:
    name = 'QA独立大屏验收' + suffix
    entry = next((value for value in saved['tenants'] if value['name'] == name), None)
    if not entry:
        # A pre-existing name without our manifest is not permission to take it over.
        assert not any(value['name'] == name for value in admin('/system/tenant/page?pageNo=1&pageSize=100')['list']), 'Existing QA name needs manual review'
        entry = {'name': name, 'username': 'screenqa' + suffix.lower(), 'password': secrets.token_urlsafe(10), 'users': {}}
        saved['tenants'].append(entry); persist()
    if not entry.get('packageId'):
        entry['packageId'] = admin('/system/tenant-package/create', {'name': name + '专用套餐', 'status': 0, 'remark': '仅自动化验收使用，不分配真实客户', 'menuIds': plan['menuIds']}); persist()
    if not entry.get('id'):
        entry['id'] = admin('/system/tenant/create', {'name': name, 'contactName': 'QA', 'contactMobile': '', 'status': 0, 'websites': [], 'packageId': entry['packageId'], 'expireTime': '2099-12-31 23:59:59', 'accountCount': 10, 'username': entry['username'], 'password': entry['password']}); persist()
    tenant = admin('/system/tenant/get?id=' + str(entry['id']))
    assert tenant['name'] == name and tenant['packageId'] == entry['packageId'], 'QA tenant changed externally; refusing reset'
    if tenant['status'] != 0:
        admin('/system/tenant/update', tenant_body(tenant, status=0), method='PUT')
    package = admin('/system/tenant-package/get?id=' + str(entry['packageId']))
    admin('/system/tenant-package/update', {**package, 'status': 0, 'menuIds': plan['menuIds']}, method='PUT')
    c = login(entry); entry['userId'] = c.user; persist()
    check(suffix + ' inherits accounts and has only the screen module', [m['code'] for m in c('/work/modules/current')['modules']] == ['screen'])

a, b = saved['tenants']
owner = login(a); foreign = login(b)
for role, menu_ids in [('viewer', [971000, 971001, 971007]), ('editor', [971000, 971001, 971003, 971007])]:
    value = a['users'].get(role)
    if not value:
        value = {'username': 'screenqa' + role, 'password': secrets.token_urlsafe(10)}; a['users'][role] = value; persist()
    if not value.get('roleId'):
        value['roleId'] = owner('/system/role/create', {'name': '大屏验收' + role, 'code': 'screen_qa_' + role, 'sort': 10, 'status': 0, 'remark': '仅自动化验收'}); persist()
    owner('/system/permission/assign-role-menu', {'roleId': value['roleId'], 'menuIds': menu_ids})
    if not value.get('id'):
        value['id'] = owner('/system/user/create', {'username': value['username'], 'nickname': 'QA ' + role, 'password': value['password'], 'postIds': [], 'sex': 0, 'remark': '仅自动化验收'}); persist()
    owner('/system/permission/assign-user-role', {'userId': value['id'], 'roleIds': [value['roleId']]})

viewer = login(a, a['users']['viewer']); editor = login(a, a['users']['editor'])
base = '/work/screen-instances'
metrics = {key: None for key in 'broadbandUsersWan,broadbandChange,enterpriseLines,enterpriseChange,oltDevices,onlineRate,openedToday,faultsToday,faultChange,satisfaction,satisfactionChange,ponUtilization,opticalIssues,offlineOnu,repairTimeliness,coreRooms,keyCustomers,slaRate,lineAlarms,monthlyTarget,accepted,confirmed,implemented,received,assigned,processing,closed,overdue,responseMinutes,repairHours'.split(',')}
metrics['oltDevices'] = 72; metrics['onlineRate'] = 99.5
payload = {'schema': 'work.telecom-screen.v1', 'meta': {'title': '独立客户运营平台', 'subtitle': '隔离验收', 'dataLabel': '独立测试数据 · 非生产', 'updatedAt': '2026-11-07T12:00:00+08:00'}, 'metrics': metrics, 'qualityTrend': [{'date': '11.07', 'value': 55}], 'issues': [], 'vipCustomers': []}
instance = owner(base, {'name': 'QA产品化验收 ' + str(int(time.time())), 'dataKind': 'customer', 'payload': payload})
saved['instanceId'] = instance['id']; persist()
path = base + '/' + instance['id']
def fresh(): return owner(path)
def members(values):
    return owner(path + '/members', {'revision': fresh()['revision'], 'members': values}, method='PUT')
def state(next): return owner(path + '/lifecycle', {'revision': fresh()['revision'], 'lifecycle': next}, method='PUT')
def body(value): return {key: value[key] for key in ['name', 'dataKind', 'payload', 'revision']}
grants = [{'userId': viewer.user, 'accessRole': 'viewer'}, {'userId': editor.user, 'accessRole': 'editor'}]

check('New customer instance is a private draft with its own business data', instance['lifecycle'] == 'draft' and viewer(path, raw=True)['code'] == 404 and foreign(path, raw=True)['code'] == 404)
check('Client cannot change tenant ownership', owner(base, {'name': 'invalid', 'dataKind': 'customer', 'payload': payload, 'tenantId': b['id']}, raw=True)['code'] == 400)
check('Foreign-tenant accounts cannot be granted membership', owner(path + '/members', {'revision': fresh()['revision'], 'members': [{'userId': foreign.user, 'accessRole': 'viewer'}]}, method='PUT', raw=True)['code'] == 400)
members(grants)
check('Viewer cannot read drafts even after membership is granted', viewer(path, raw=True)['code'] == 404)
editable = editor(path); editable['payload']['metrics']['oltDevices'] = 73
editor(path, body(editable), method='PUT')
check('Authorized editor maintains independent data', fresh()['payload']['metrics']['oltDevices'] == 73)
check('Old editor revision cannot overwrite a concurrent save', editor(path, body(editable), method='PUT', raw=True)['code'] == 409)
check('Editor cannot publish or manage members', editor(path + '/lifecycle', {'revision': fresh()['revision'], 'lifecycle': 'published'}, method='PUT', raw=True)['code'] == 403 and editor(path + '/members', raw=True)['code'] == 403)
state('published')
check('Published instance can be displayed by its explicitly authorized viewer', viewer(path)['payload']['metrics']['oltDevices'] == 73)
check('Display-only role cannot modify data or create instances', viewer(path, body(fresh()), method='PUT', raw=True)['code'] == 403 and viewer(base, {'name': 'invalid', 'dataKind': 'customer', 'payload': payload}, raw=True)['code'] == 403)
anonymous = Api.__new__(Api); anonymous.base = admin.base; anonymous.headers = {'tenant-id': str(a['id'])}
check('Published does not mean anonymous', anonymous(path, raw=True)['code'] != 0)
state('draft'); check('Unpublishing blocks the same viewer token', viewer(path, raw=True)['code'] == 404); state('published')
members([grants[1]]); check('Removing a member blocks the same token', viewer(path, raw=True)['code'] == 404); members(grants)
state('archived'); check('Archive preserves data and denies members', fresh()['payload']['metrics']['oltDevices'] == 73 and editor(path, raw=True)['code'] == 404)
state('draft'); check('Restore does not accidentally republish', fresh()['lifecycle'] == 'draft' and viewer(path, raw=True)['code'] == 404); state('published')
check('A subscribed foreign customer still cannot read another customer data', foreign(path, raw=True)['code'] == 404)
check('Screen-only customer cannot access base CRM or report business APIs', owner('/crm/customer/page?pageNo=1&pageSize=1', raw=True)['code'] == 403 and owner('/report/go-view/project/my-page?pageNo=1&pageSize=1', raw=True)['code'] == 403)

package = admin('/system/tenant-package/get?id=' + str(a['packageId']))
try:
    for label, changed in [
        ('Removing product entitlement blocks existing sessions', {**package, 'menuIds': [x for x in package['menuIds'] if x != 971007]}),
        ('Removing the module blocks direct API access', {**package, 'menuIds': admin('/work/modules/plan', {'modules': []})['menuIds']}),
        ('Disabling the package blocks direct API access', {**package, 'status': 1})
    ]:
        admin('/system/tenant-package/update', changed, method='PUT')
        check(label, owner(path, raw=True)['code'] == 403)
        admin('/system/tenant-package/update', package, method='PUT')
    check('Restoring the package restores original data without a new token', owner(path)['payload']['metrics']['oltDevices'] == 73)
finally:
    admin('/system/tenant-package/update', package, method='PUT')

tenant = admin('/system/tenant/get?id=' + str(a['id']))
try:
    admin('/system/tenant/update', tenant_body(tenant, expireTime='2020-01-01 00:00:00'), method='PUT')
    check('Tenant expiry blocks the existing data session', owner(path, raw=True)['code'] != 0)
    admin('/system/tenant/update', tenant_body(tenant), method='PUT')
    admin('/system/tenant/update', tenant_body(tenant, status=1), method='PUT')
    check('Tenant disable blocks the existing data session', owner(path, raw=True)['code'] != 0)
finally:
    admin('/system/tenant/update', tenant_body(tenant), method='PUT')

# Package menu changes intentionally trim non-admin roles; restore only our QA roles for UI tests.
for role, menu_ids in [('viewer', [971000, 971001, 971007]), ('editor', [971000, 971001, 971003, 971007])]:
    admin_owner = login(a)
    admin_owner('/system/permission/assign-role-menu', {'roleId': a['users'][role]['roleId'], 'menuIds': menu_ids})

(folder / 'product-api-verification.json').write_text(json.dumps({'checks': checks, 'tenantIds': [a['id'], b['id']], 'instanceId': instance['id'], 'source': admin.base, 'realCustomerChanges': False, 'testedAt': time.time()}, ensure_ascii=False, indent=2), 'utf8')
print('Verified', len(checks), 'product checks. QA credentials are stored locally, never printed.')
