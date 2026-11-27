import json,uuid
from work_api import ROOT,Api
from composition_api import client
admin,suffix=client();folder=ROOT/'.runtime/appliance';e=json.loads((folder/('canvas-custom-native'+suffix+'.json')).read_text('utf8'));accounts=json.loads((folder/('canvas-accounts'+suffix+'.json')).read_text('utf8'));a=Api.__new__(Api);a.base=admin.base;a.headers={'Content-Type':'application/json','tenant-id':admin.headers['tenant-id']};r=a('/system/auth/login',{k:accounts['employee'][k] for k in ['username','password']});a.headers['Authorization']='Bearer '+r['accessToken'];f=folder/('canvas-ai-runtime'+suffix+'.json');state=json.loads(f.read_text('utf8')) if f.exists() else {}
if 'run' not in state:
 r=a('/work/portal/apps/'+e['entryId']+'/ai-runs',{'requestKey':uuid.uuid4().hex,'message':'研发部希望三名员工参加数据分析培训，预算2400元，培训日期待确定。请整理三项待确认事项。'});state['run']=r['id'];f.write_text(json.dumps(state),'utf8')
r=a('/work/portal/ai-runs/'+state['run']);state['state']=r['state'];state['result']=r.get('result');state['error']=r.get('error_message');state['checks']=['Ordinary author creates publishes and adjusts a native AI application','Administrator distributes it to authorized employee role']+(['Employee successfully uses newly published AI application'] if r['state']=='SUCCEEDED' else []);f.write_text(json.dumps(state,ensure_ascii=False,indent=2),'utf8');print('Employee native AI',r['state'])
