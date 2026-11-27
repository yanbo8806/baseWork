from work_api import ROOT
from pathlib import Path
import json,subprocess,time,urllib.request
folder=ROOT/'.runtime/appliance/isolated-install-20261125';state=json.loads((folder/'installation.json').read_text('utf8'));release=Path(state['release']);account=json.loads((folder/'bootstrap-admin.json').read_text('utf8'));origin='http://127.0.0.1:'+str(state['port']);headers={'Content-Type':'application/json','tenant-id':str(state['tenantId'])}
def call(path,data=None):
 result=json.load(urllib.request.urlopen(urllib.request.Request(origin+'/admin-api'+path,data=None if data is None else json.dumps(data).encode(),headers=headers),timeout=120));assert result.get('code')==0,result;return result['data']
def login():headers['Authorization']='Bearer '+call('/system/auth/login',{'username':account['username'],'password':account['password']})['accessToken']
login();fixture=json.loads((ROOT/'.runtime/appliance/standalone-verification.json').read_text('utf8'));url='/work/workspace/apps/'+fixture['appId']+'/entities/requests/rows';before=call(url);assert before['total']==1
subprocess.run(['python',str(release/'install-appliance.py'),'stop','--instance',str(folder)],check=True)
subprocess.run(['python',str(release/'install-appliance.py'),'start','--instance',str(folder)],check=True)
login();after=call(url);assert after==before,'Application data changed across restart';bootstrap=call('/work/workspace/bootstrap');assert bootstrap['canManageTools']
(ROOT/'.runtime/appliance/standalone-restart-verification.json').write_text(json.dumps({'applicationId':fixture['appId'],'recordsRetained':after['total'],'approvalState':after['items'][0]['workflow_state'],'toolAdminRetained':True,'method':'Installer stop/start, same customer volumes and credentials'},indent=2),'utf8');print('PASS independent appliance restart retains records, approval and administrator grants')
