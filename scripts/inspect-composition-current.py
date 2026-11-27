import json,sys
from work_api import ROOT
from composition_api import client
api,edition=client()
p=ROOT/('.runtime/appliance/composition-data-ai'+edition+'.json')
if p.exists():
 e=json.loads(p.read_text('utf8'));run=api('/work/ai-studio/runs/'+e['runId']);e['status']=run['status'];e['resultPresent']=bool(run.get('result'));p.write_text(json.dumps(e,ensure_ascii=False,indent=2),'utf8');print('Dataset AI',e['status'],e['resultPresent'])
p=ROOT/'.runtime/appliance/composition-shared-services.json'
if p.exists() and not edition:
 e=json.loads(p.read_text('utf8'));r=api('/work/workspace/reports/'+e['reportId']);e['reportStatus']=r['status'];p.write_text(json.dumps(e,ensure_ascii=False,indent=2),'utf8');print('Shared source report',r['status'])
