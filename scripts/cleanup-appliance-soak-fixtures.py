"""Remove only explicitly named automated load fixtures after all load accounts are stopped."""
from work_api import ROOT,sql,quote
import json
accounts=json.loads((ROOT/'.runtime/appliance/load-accounts.json').read_text('utf8'));ids=','.join(str(a['id']) for a in accounts)
active=int(sql('SELECT COUNT(*) FROM system_users WHERE id IN ('+ids+') AND status=0 AND deleted=0').strip());assert active==0,'Load users still active; refusing cleanup'
apps=[line.split('\t')[0] for line in sql("SELECT id FROM work_workspace_app WHERE owner_id IN ("+ids+") AND name LIKE '持续验收 workload%' ").splitlines() if line.strip()]
for app in apps:
 value=quote(app)
 sql('DELETE FROM work_workspace_link WHERE app_id='+value+'; DELETE FROM work_workspace_row WHERE app_id='+value+'; DELETE FROM work_workspace_audit WHERE app_id='+value+'; DELETE FROM work_workspace_release WHERE app_id='+value+'; DELETE FROM work_workspace_member WHERE app_id='+value+'; DELETE FROM work_workspace_model WHERE app_id='+value+'; DELETE FROM work_workspace_record WHERE app_id='+value+'; DELETE FROM work_workspace_app WHERE id='+value+';')
(ROOT/'.runtime/appliance/soak-cleanup.json').write_text(json.dumps({'removedAutomatedApps':apps,'loadUsersDisabled':len(accounts)},indent=2),'utf8');print('Removed',len(apps),'automated load applications; demonstration data retained.')
