"""Private local QA client shared by demo preparation; never points at a customer server."""
import importlib.util,json,urllib.request,urllib.error,uuid
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
FOLDER=ROOT/'.runtime/pipe-erp'
state=json.loads((FOLDER/'instance/installation.json').read_text('utf8'))
assert state['company']=='管材ERP验收企业' and state['port']==8190 and state['status']=='ready'
BASE='http://127.0.0.1:8190/admin-api'
spec=importlib.util.spec_from_file_location('manage',ROOT/'scripts/manage-standalone.py');manager=importlib.util.module_from_spec(spec);spec.loader.exec_module(manager)
cmd=manager.command(FOLDER/'instance',state,Path(state['release']))
sql=lambda value:manager.sql(cmd,value)
q=manager.quoted
key=lambda:uuid.uuid4().hex
class Api:
 def __init__(self,account):
  self.headers={'Content-Type':'application/json','tenant-id':str(state['tenantId'])}
  login=self.call('/system/auth/login',{k:account[k] for k in ('username','password')});self.user=login['userId'];self.headers['Authorization']='Bearer '+login['accessToken']
 def call(self,path,data=None,method=None):
  req=urllib.request.Request(BASE+path,data=None if data is None else json.dumps(data,ensure_ascii=False).encode(),headers=self.headers,method=method)
  try: result=json.load(urllib.request.urlopen(req,timeout=90))
  except urllib.error.HTTPError as e:result=json.load(e)
  if result.get('code')!=0:raise RuntimeError(path+': '+str(result.get('code'))+' '+str(result.get('msg')))
  return result['data']
 def pipe(self,path,data=None):return self.call('/work/pipe/'+path,data)
 def upload(self,path,content,name,params=''):
  boundary=key();crlf=bytes([13,10]);body=('--'+boundary).encode()+crlf+('Content-Disposition: form-data; name="file"; filename="'+name+'"').encode()+crlf+b'Content-Type: application/octet-stream'+crlf+crlf+content+crlf+('--'+boundary+'--').encode()+crlf
  req=urllib.request.Request(BASE+path+params,data=body,headers={**self.headers,'Content-Type':'multipart/form-data; boundary='+boundary})
  result=json.load(urllib.request.urlopen(req,timeout=90))
  if result.get('code')!=0:raise RuntimeError(str(result.get('msg')))
  return result['data']
admin=Api(json.loads((FOLDER/'instance/bootstrap-admin.json').read_text('utf8')))
