from work_api import Api,ROOT
import json,uuid,time
api=Api();fixture=json.loads((ROOT/'.runtime/appliance/application-verification.json').read_text('utf8'));base='/work/workspace';checks=[]
payload={'title':'生产线改进与数字化实施建议','cutoff':'2026-11-25','documents':[fixture['documentId']],'includeAi':True,'requestKey':uuid.uuid4().hex}
report=api(base+'/apps/'+fixture['appId']+'/research',payload);rid=report['id']
for _ in range(30):
 report=api(base+'/reports/'+rid)
 if report['status']=='RUNNING':break
 time.sleep(1)
assert report['status']=='RUNNING','report must begin before cancellation test'
cancelled=api(base+'/reports/'+rid+'/control',{'action':'CANCEL'});assert cancelled['status']=='CANCELLED';checks.append('running report can be cancelled')
retried=api(base+'/reports/'+rid+'/control',{'action':'RETRY'});assert retried['status']=='QUEUED' and retried['job_generation']==cancelled['job_generation']+1;checks.append('retry uses fresh generation')
cancelled=api(base+'/reports/'+rid+'/control',{'action':'CANCEL'});assert cancelled['status']=='CANCELLED'
time.sleep(55)
report=api(base+'/reports/'+rid);assert report['status']=='CANCELLED' and report.get('result') is None;checks.append('old model completion cannot overwrite cancelled or retried generation')
(ROOT/'.runtime/appliance/report-cancellation-verification.json').write_text(json.dumps({'reportId':rid,'checks':checks},indent=2),'utf8');print('PASS',checks)
