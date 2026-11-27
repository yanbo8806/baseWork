import json
from work_api import ROOT,Api
folder=ROOT/'.runtime/appliance/video-20261126';p=folder/'demo.json';e=json.loads(p.read_text('utf8'));api=Api();base='/work/workspace/apps/'+e['appId'];found=None
for r in api(base+'/flow-runs'):
 item=api(base+'/flow-runs/'+r['id'])
 if item['input'].get('recordKey')==e['receipt']:found=item;break
if not found:print('Waiting for automatic trigger');raise SystemExit(0)
e['runId']=found['id'];e['state']=found['state'];e['completed']=found['state']=='COMPLETED';e['reportId']=found['result'].get('report',{}).get('id');p.write_text(json.dumps(e,ensure_ascii=False,indent=2),'utf8');print('Video example',found['state'],found.get('error_message'))
if e['completed']:
 report=api('/work/workspace/reports/'+e['reportId']);assert report['status']=='COMPLETED';assert found['result']['update']['grade']=='P4';(folder/'completed-run.json').write_text(json.dumps(found,ensure_ascii=False,indent=2),'utf8');(folder/'completed-report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),'utf8')
