"""Archive this task's exact QA instances and disable its QA tenants, preserving recovery."""
import json
import sys
from datetime import datetime, timezone
from work_api import Api, ROOT

sys.stdout.reconfigure(encoding='utf-8')
folder = ROOT / '.runtime/telecom-screen'
file = folder / 'product-test-accounts.json'
saved = json.loads(file.read_text('utf8'))
assert saved['purpose'] == 'screen-product-qa'
admin = Api()
archived = []
disabled = []
for entry in saved['tenants']:
    tenant = admin('/system/tenant/get?id=' + str(entry['id']))
    assert tenant['name'] == entry['name'] and tenant['name'].startswith('QA独立大屏验收')
    assert tenant['packageId'] == entry['packageId'], 'QA tenant changed externally'
    if tenant['status'] == 0:
        client = Api.__new__(Api); client.base = admin.base; client.headers = {'tenant-id': str(entry['id']), 'Content-Type': 'application/json'}
        auth = client('/system/auth/login', {'username': entry['username'], 'password': entry['password']})
        client.headers['Authorization'] = 'Bearer ' + auth['accessToken']
        for row in client('/work/screen-instances'):
            if row['accessRole'] != 'owner' or not row['name'].startswith('QA') or row['lifecycle'] == 'archived':
                continue
            client('/work/screen-instances/' + row['id'] + '/lifecycle', {'revision': row['revision'], 'lifecycle': 'archived'}, method='PUT')
            archived.append(row['id'])
        body = {key: tenant.get(key) for key in ['id', 'name', 'contactName', 'contactMobile', 'status', 'websites', 'packageId', 'expireTime', 'accountCount']}
        body['status'] = 1
        admin('/system/tenant/update', body, method='PUT')
        disabled.append(entry['id'])

qa_file = folder / 'test-instance.json'
if qa_file.exists():
    qa = json.loads(qa_file.read_text('utf8'))
    assert qa['name'].startswith('QA') and qa['id'] != '3c50817c-68d3-4483-bff2-2cd0181bf762'
    value = admin('/work/screen-instances/' + qa['id'])
    assert value['name'] == qa['name'] and value['accessRole'] == 'owner'
    if value['lifecycle'] != 'archived':
        admin('/work/screen-instances/' + qa['id'] + '/lifecycle', {'revision': value['revision'], 'lifecycle': 'archived'}, method='PUT')
        archived.append(qa['id'])

(folder / 'product-qa-cleanup.json').write_text(json.dumps({'archivedInstances': archived, 'disabledQaTenants': disabled, 'deletedData': False, 'finishedAt': datetime.now(timezone.utc).isoformat()}, indent=2), 'utf8')
print('QA instances archived:', len(archived), '; QA tenants disabled:', len(disabled), '; no customer data deleted.')
