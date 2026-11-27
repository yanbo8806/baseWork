import json,sys,urllib.request,urllib.error
from work_api import ROOT,Api
def client():
 if '--standalone' not in sys.argv:return Api(),''
 folder=ROOT/'.runtime/appliance/isolated-install-20261125';state=json.loads((folder/'installation.json').read_text('utf8'));account=json.loads((folder/'bootstrap-admin.json').read_text('utf8'))
 api=Api.__new__(Api);api.base='http://127.0.0.1:'+str(state['port'])+'/admin-api';api.headers={'Content-Type':'application/json','tenant-id':str(state['tenantId'])}
 login=api('/system/auth/login',{k:account[k] for k in ['username','password']});api.user=login['userId'];api.headers['Authorization']='Bearer '+login['accessToken'];return api,'-standalone'
