"""Government isolation checks using the existing dedicated screen QA tenants only."""
import copy
import json
import time
from pathlib import Path
from work_api import Api, ROOT
from screen_data_qa import rows

admin = Api()
registry = json.loads((ROOT / '.runtime/telecom-screen/product-test-accounts.json').read_text('utf8'))
assert registry['purpose'] == 'screen-product-qa'
entries = registry['tenants']
assert len(entries) == 2
folder = ROOT / '.runtime/government-screen/qa'
checks, snapshots, clients = [], [], []
instance_id = None

def check(name, ok):
    assert ok, name
    checks.append(name)
    print('PASS', name, flush=True)

def tenant_body(value, **changes):
    body = {k: value.get(k) for k in ['id', 'name', 'contactName', 'contactMobile', 'status', 'websites', 'packageId', 'expireTime', 'accountCount']}
    return {**body, **changes}

def login(entry, user=None):
    client = Api.__new__(Api)
    client.base = admin.base
    client.headers = {'Content-Type': 'application/json', 'tenant-id': str(entry['id'])}
    account = user or entry
    auth = client('/system/auth/login', {'username': account['username'], 'password': account['password']})
    client.headers['Authorization'] = 'Bearer ' + auth['accessToken']
    client.user = auth['userId']
    return client

try:
    for entry in entries:
        tenant = admin('/system/tenant/get?id=' + str(entry['id']))
        assert tenant['name'] == entry['name'] and tenant['name'].startswith('QA独立大屏验收')
        assert tenant['packageId'] == entry['packageId']
        package = admin('/system/tenant-package/get?id=' + str(entry['packageId']))
        peers = rows('saas', 'system_tenant', ['id'], ' WHERE package_id=' + str(entry['packageId']) + ' AND deleted=0')
        assert [p['id'] for p in peers] == [entry['id']], 'QA package is shared; refuse to modify it'
        role_ids = rows('saas', 'system_role', ['id'], ' WHERE tenant_id=' + str(entry['id']) + ' AND deleted=0')
        role_menus = {r['id']: [v['menu_id'] for v in rows('saas', 'system_role_menu', ['menu_id'], ' WHERE tenant_id=' + str(entry['id']) + ' AND role_id=' + str(r['id']) + ' AND deleted=0')] for r in role_ids}
        snapshots.append({'tenant': tenant, 'package': package, 'roleMenus': role_menus})
        (folder / 'access-restore-state.json').write_text(json.dumps(snapshots, ensure_ascii=False, indent=2), 'utf8')
        admin('/system/tenant/update', tenant_body(tenant, status=0, expireTime='2099-12-31 23:59:59'), method='PUT')
        enabled = {**package, 'status': 0, 'menuIds': sorted(set(package['menuIds']) | set(range(971000, 971007)) | {971010})}
        admin('/system/tenant-package/update', enabled, method='PUT')
        clients.append(login(entry))
    owner, foreign = clients
    a = entries[0]
    for role, menu_ids in [('viewer', [971000, 971001, 971010]), ('editor', [971000, 971001, 971003, 971010])]:
        owner('/system/permission/assign-role-menu', {'roleId': a['users'][role]['roleId'], 'menuIds': menu_ids})
    viewer, editor = login(a, a['users']['viewer']), login(a, a['users']['editor'])
    payload = json.loads((ROOT / 'app/yudao/yudao-server/src/test/resources/safety/government-v1.json').read_text('utf8'))
    base = '/work/screen-instances'
    instance = owner(base, {'name': 'QA government access ' + str(int(time.time())), 'product': 'government-v1', 'dataKind': 'demo', 'payload': payload})
    instance_id = instance['id']
    path = base + '/' + instance_id
    fresh = lambda: owner(path)
    body = lambda data: {k: data[k] for k in ['name', 'dataKind', 'revision', 'payload']}
    def state(value):
        return owner(path + '/lifecycle', {'revision': fresh()['revision'], 'lifecycle': value}, method='PUT')
    grants = [{'userId': a['users']['viewer']['id'], 'accessRole': 'viewer'}, {'userId': a['users']['editor']['id'], 'accessRole': 'editor'}]
    def members(values):
        return owner(path + '/members', {'revision': fresh()['revision'], 'members': values}, method='PUT')
    check('Government starts private to its owner', viewer(path, raw=True)['code'] == 404 and editor(path, raw=True)['code'] == 404)
    check('Another subscribed enterprise cannot read the government instance', foreign(path, raw=True)['code'] == 404)
    members(grants)
    check('Viewer cannot read drafts after explicit membership', viewer(path, raw=True)['code'] == 404)
    editable = editor(path)
    editable['payload']['metrics']['todayCases'] = 0
    editor(path, body(editable), method='PUT')
    check('Editor saves zero and tenant-scoped domain records', fresh()['payload']['metrics']['todayCases'] == 0)
    check('Concurrent old revision is rejected', editor(path, body(editable), method='PUT', raw=True)['code'] == 409)
    check('Editor cannot publish or change members', editor(path + '/lifecycle', {'revision': fresh()['revision'], 'lifecycle': 'published'}, method='PUT', raw=True)['code'] == 403 and editor(path + '/members', raw=True)['code'] == 403)
    state('published')
    check('Viewer reads explicitly shared published government data', viewer(path)['payload']['metrics']['todayCases'] == 0)
    check('Viewer cannot save data', viewer(path, body(fresh()), method='PUT', raw=True)['code'] == 403)
    anonymous = Api.__new__(Api)
    anonymous.base, anonymous.headers = admin.base, {'tenant-id': str(a['id'])}
    check('Published government data still requires login', anonymous(path, raw=True)['code'] != 0)
    state('draft')
    check('Withdrawal blocks the existing viewer token', viewer(path, raw=True)['code'] == 404)
    state('published')
    members([grants[1]])
    check('Removing a member blocks its existing token', viewer(path, raw=True)['code'] == 404)
    members(grants)
    owner('/system/permission/assign-role-menu', {'roleId': a['users']['viewer']['roleId'], 'menuIds': [971000, 971001]})
    check('Revoking role product access blocks an existing viewer token', viewer(path, raw=True)['code'] == 403)
    enabled = admin('/system/tenant-package/get?id=' + str(a['packageId']))
    admin('/system/tenant-package/update', {**enabled, 'menuIds': [x for x in enabled['menuIds'] if x != 971010]}, method='PUT')
    check('Revoking package product access blocks existing owner token', owner(path, raw=True)['code'] == 403)
    admin('/system/tenant-package/update', enabled, method='PUT')
    admin('/system/tenant-package/update', {**enabled, 'status': 1}, method='PUT')
    check('Disabled package blocks direct government API access', owner(path, raw=True)['code'] == 403)
    admin('/system/tenant-package/update', enabled, method='PUT')
    active_tenant = admin('/system/tenant/get?id=' + str(a['id']))
    admin('/system/tenant/update', tenant_body(active_tenant, expireTime='2020-01-01 00:00:00'), method='PUT')
    check('Expired tenant cannot use its prior government data session', owner(path, raw=True)['code'] != 0)
    admin('/system/tenant/update', tenant_body(active_tenant), method='PUT')
    state('archived')
    check('Archiving retains data while closing member access', fresh()['payload']['metrics']['todayCases'] == 0 and editor(path, raw=True)['code'] == 404)
finally:
    restoration_errors = []
    for index, snapshot in enumerate(snapshots):
        try:
            entry = entries[index]
            admin('/system/tenant/update', tenant_body(snapshot['tenant'], status=0, expireTime='2099-12-31 23:59:59'), method='PUT')
            current_package = admin('/system/tenant-package/get?id=' + str(entry['packageId']))
            admin('/system/tenant-package/update', {**current_package, 'status': 0, 'menuIds': sorted(set(current_package['menuIds']) | set(range(971000, 971007)) | {971010})}, method='PUT')
            client = login(entry)
            if index == 0 and instance_id:
                current = client('/work/screen-instances/' + instance_id)
                if current['lifecycle'] == 'archived':
                    current = client('/work/screen-instances/' + instance_id + '/lifecycle', {'revision': current['revision'], 'lifecycle': 'draft'}, method='PUT')
                current = client('/work/screen-instances/' + instance_id + '/members', {'revision': current['revision'], 'members': []}, method='PUT')
                client('/work/screen-instances/' + instance_id + '/lifecycle', {'revision': current['revision'], 'lifecycle': 'archived'}, method='PUT')
            admin('/system/tenant-package/update', snapshot['package'], method='PUT')
            for role_id, menu_ids in snapshot['roleMenus'].items():
                client('/system/permission/assign-role-menu', {'roleId': int(role_id), 'menuIds': menu_ids})
            admin('/system/tenant/update', tenant_body(snapshot['tenant']), method='PUT')
        except Exception as error:
            restoration_errors.append(type(error).__name__ + ': restore QA tenant ' + str(entries[index]['id']))
    (folder / 'access-verification.json').write_text(json.dumps({'checks': checks, 'qaInstance': instance_id, 'qaTenantIds': [v['id'] for v in entries], 'restorationErrors': restoration_errors, 'restored': not restoration_errors}, indent=2), 'utf8')
    if restoration_errors:
        raise RuntimeError('; '.join(restoration_errors))
