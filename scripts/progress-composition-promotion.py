import json,sys
from work_api import Api,ROOT
from composition_api import client
api,edition=client();file=ROOT/('.runtime/appliance/composition-run'+edition+'.json');e=json.loads(file.read_text('utf8'));base='/work/workspace/apps/'+e['appId'];runs=api(base+'/flow-runs');run=None
for item in runs:
 value=api(base+'/flow-runs/'+item['id'])
 if value['input'].get('recordKey')==e['receipt']:run=value;break
if not run:print('No run yet');sys.exit(0)
e['runId']=run['id'];print('STATE',run['state'],'STEP',run['cursor_step'],'ERROR',run.get('error_message'))
employees=api(base+'/entities/employees/rows')['items'];employee=next(x for x in employees if x['employee_no']=='EMP001')
if run['state']=='WAITING_APPROVAL':
 assert employee['grade']=='P3';assert run['result']['check']['counts']['MATCH']==1;assert run['result'].get('documents');print('PASS no grade write before native approval; check and attachment persisted')
 if '--approve' in sys.argv:
  task=next(t for t in api('/work/workspace/flow-inbox') if t['id']==run['id']);api('/work/workspace/flow-inbox/'+task['taskId'],{'approve':True,'reason':'演示验证：人工核对任职、绩效、培训和证书，批准P3晋升P4。'});print('Native approval completed')
if run['state']=='COMPLETED':
 assert employee['grade']=='P4';assert run['result']['approval']['approved'];assert run['result']['dataset']['groups'];report=api('/work/workspace/reports/'+run['result']['report']['id']);assert report['status']=='COMPLETED';assert any(s.get('type')=='FLOW' for s in report['snapshot']['sources']);print('PASS full chain: grade P4, dataset refreshed, sourced report completed');e['completed']=True
file.write_text(json.dumps(e,ensure_ascii=False,indent=2),'utf8');(ROOT/('.runtime/appliance/composition-run-result'+edition+'.json')).write_text(json.dumps(run,ensure_ascii=False,indent=2),'utf8')
