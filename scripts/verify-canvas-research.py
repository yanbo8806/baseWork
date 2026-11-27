import json,urllib.request
from work_api import ROOT,Api
from composition_api import client
admin,suffix=client();folder=ROOT/'.runtime/appliance';s=json.loads((folder/('canvas-demo'+suffix+'.json')).read_text('utf8'));accounts=json.loads((folder/('canvas-accounts'+suffix+'.json')).read_text('utf8'));a=Api.__new__(Api);a.base=admin.base;a.headers={'Content-Type':'application/json','tenant-id':admin.headers['tenant-id']};r=a('/system/auth/login',{k:accounts['designer'][k] for k in ['username','password']});a.headers['Authorization']='Bearer '+r['accessToken'];r=a('/work/workspace/reports/'+s['research']);assert r['status']=='COMPLETED';checks=['Report generated from local material knowledge source dataset and check context'];assert r['snapshot']['sources'];assert len(r['result']['interpretation'])>200
out=folder/('canvas-report'+suffix);out.mkdir(exist_ok=True)
for ext,magic in [('pdf',b'%PDF'),('docx',b'PK')]:
 data=urllib.request.urlopen(urllib.request.Request(a.base+'/work/workspace/reports/'+r['id']+'/export?format='+ext,headers=a.headers)).read();assert data.startswith(magic);(out/('research.'+ext)).write_bytes(data);checks.append(ext+' exports verified')
(folder/('canvas-research'+suffix+'.json')).write_text(json.dumps({'checks':checks,'report':r['id'],'status':r['status'],'model':r['result'].get('model'),'sourceCount':len(r['snapshot']['sources'])},ensure_ascii=False,indent=2),'utf8');print('PASS',checks)
