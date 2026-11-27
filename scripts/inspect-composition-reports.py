import json,sys
from composition_api import client
from work_api import ROOT
api,edition=client();e=json.loads((ROOT/('.runtime/appliance/composition-run'+edition+'.json')).read_text('utf8'));r=api('/work/workspace/apps/'+e['appId']+'/flow-runs/'+e['runId']);report=api('/work/workspace/reports/'+r['result']['report']['id']);print('REPORT',report['status'],report.get('error_message'),report['id'])
if report['status']=='COMPLETED':
 print(report['result']['interpretation'])
 out=ROOT/('.runtime/appliance/composition-report'+edition+'.json');out.write_text(json.dumps(report,ensure_ascii=False,indent=2),'utf8')
