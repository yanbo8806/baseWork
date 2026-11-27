import json
from work_api import ROOT,Api
from composition_api import client
admin,suffix=client();evidence=json.loads((ROOT/('.runtime/appliance/portal-ai-test'+suffix+'.json')).read_text('utf8'));account=json.loads((ROOT/('.runtime/appliance/portal-accounts'+suffix+'.json')).read_text('utf8'))['employee'];a=Api.__new__(Api);a.base=admin.base;a.headers={'Content-Type':'application/json','tenant-id':admin.headers['tenant-id']};r=a('/system/auth/login',{k:account[k] for k in ['username','password']});a.headers['Authorization']='Bearer '+r['accessToken']
states=[]
for id in evidence['runs']:
 result=a('/work/portal/ai-runs/'+id);states.append(result['state']);print(result['state'],result.get('error_message') or '',len(result.get('result',{}).get('answer','')))
if all(s=='SUCCEEDED' for s in states):evidence['checks'].append('Knowledge and business native AI returned real answers');evidence['states']=states;(ROOT/('.runtime/appliance/portal-ai-test'+suffix+'.json')).write_text(json.dumps(evidence,ensure_ascii=False,indent=2),'utf8')
