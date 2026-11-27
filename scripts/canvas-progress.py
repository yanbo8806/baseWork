import json
from work_api import ROOT,Api
from composition_api import client
a,suffix=client();f=ROOT/('.runtime/appliance/canvas-demo'+suffix+'.json');s=json.loads(f.read_text('utf8'));accounts=json.loads((ROOT/('.runtime/appliance/canvas-accounts'+suffix+'.json')).read_text('utf8'));d=Api.__new__(Api);d.base=a.base;d.headers={'Content-Type':'application/json','tenant-id':a.headers['tenant-id']};r=d('/system/auth/login',{k:accounts['designer'][k] for k in ['username','password']});d.headers['Authorization']='Bearer '+r['accessToken'];base='/work/workspace/apps/'+s['app'];runs=d(base+'/flow-runs')
if runs:
 run=d(base+'/flow-runs/'+runs[0]['id']);s['run']=run['id'];result=run['result'];s['runState']=run['state'];
 if result.get('ai'):s['flowAi']=result['ai']['id']
 if result.get('report'):s['flowReport']=result['report']['id']
 f.write_text(json.dumps(s,ensure_ascii=False,indent=2),'utf8');print(json.dumps({'state':run['state'],'step':run['cursor_step'],'error':run['error_message']},ensure_ascii=False))
else:print('No flow run yet')
