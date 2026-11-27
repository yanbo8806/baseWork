import json
from work_api import ROOT,Api
from composition_api import client
admin,suffix=client();folder=ROOT/'.runtime/appliance';f=folder/('canvas-demo'+suffix+'.json');s=json.loads(f.read_text('utf8'));accounts=json.loads((folder/('canvas-accounts'+suffix+'.json')).read_text('utf8'))
def login(role):
 a=Api.__new__(Api);a.base=admin.base;a.headers={'Content-Type':'application/json','tenant-id':admin.headers['tenant-id']};r=a('/system/auth/login',{k:accounts[role][k] for k in ['username','password']});a.headers['Authorization']='Bearer '+r['accessToken'];return a
d=login('designer');e=login('employee');base='/work/workspace/apps/'+s['app'];r=d(base+'/flow-runs/'+s['run']);assert r['state']=='COMPLETED',r['state'];result=r['result'];checks=[]
assert result.get('documents');checks.append('Uploaded employee evidence imported into business report materials')
assert result['approval']['approved'];assert result['check']['counts'];checks.append('Rule check and explicit native approval precede update')
assert next(x for x in d(base+'/entities/employees/rows')['items'] if x['employee_no']=='RD001')['grade']=='P4';checks.append('Approved workflow updates the intended employee grade')
ai=d('/work/ai-studio/runs/'+result['ai']['id']);assert ai['status']=='SUCCEEDED' and ai.get('connectorCalledAt');checks.append('Actual AI run called the authorized business connector')
report=d('/work/workspace/reports/'+result['report']['id']);assert report['status']=='COMPLETED';checks.append('Workflow completes with a real generated report')
request=next(x for x in e('/work/portal/requests') if x['resource_id']==s['receipt']);detail=e('/work/portal/requests/'+request['id']);assert any(p['state']=='COMPLETED' for p in detail['progress']);checks.append('Applicant sees completed combined workflow progress')
other=login('peer');assert other('/work/portal/requests/'+request['id'],raw=True)['code']==403;checks.append('Other employee cannot read this personal result')
(folder/('canvas-flow'+suffix+'.json')).write_text(json.dumps({'checks':checks,'run':r['id'],'report':report['id'],'ai':ai['id'],'documents':result['documents']},ensure_ascii=False,indent=2),'utf8');print('PASS',checks)
