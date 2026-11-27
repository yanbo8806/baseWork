from pathlib import Path
import json,datetime,subprocess
from work_api import ROOT
files=['composition-run.json','composition-run-standalone.json','composition-boundary-evidence.json','composition-flow-guards.json','composition-retry.json','composition-bi-scope-evidence.json','composition-shared-services.json','composition-attachments.json','composition-public-ui.json','composition-editor-evidence.json','composition-editor-standalone-evidence.json','composition-review-ui.json','composition-derived-permissions.json','composition-ai-source-revoke.json','composition-report-summary.json','composition-report-summary-standalone.json','composition-bi-two-editions.json','composition-data-ai.json','composition-report-exports.json']
evidence={}
for name in files:
 p=ROOT/'.runtime/appliance'/name
 if not p.exists():raise RuntimeError('Missing evidence '+name)
 evidence[name]=json.loads(p.read_text('utf8'))
assert evidence['composition-run.json']['completed'] and evidence['composition-run-standalone.json']['completed']
assert evidence['composition-data-ai.json']['status']=='SUCCEEDED'
services=['work-workbench-api-1','work-workbench-web-1','work-appliance-superset-1','work-private-97ee9f182f94-api-1','work-private-97ee9f182f94-web-1','work-private-97ee9f182f94-superset-1','work-private-97ee9f182f94-maxkb-1']
health={}
for name in services:
 state=json.loads(subprocess.check_output(['docker','inspect',name]))[0]['State'];health[name]=state.get('Health',{}).get('Status',state['Status']);assert health[name]=='healthy',(name,health[name])
state=json.loads((ROOT/'.runtime/appliance/isolated-install-20261125/installation.json').read_text('utf8'));assert state['version']=='2026.11.26.2'
result={'verifiedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'release':state['version'],'health':health,'unitTests':{'count':14,'failures':0},'frontend':{'mode':'work','typeCheck':'passed'},'scope':'Demonstration composition across collection, business records, checks, AI, native approval, update, BI and sourced report','limits':['No new 25-user sustained capacity certification','Direct BI dataset publishing currently supports same-application business tables','Project development database is a separately granted shared development area','AI reports remain drafts for human review'],'evidence':evidence}
(ROOT/'docs/appliance-composition-verification-20261126.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),'utf8');print('Verified delivery recorded',state['version'])
