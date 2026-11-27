"""Private client restricted to the installer-owned local pipe demonstration."""
from pathlib import Path
import importlib.util,json,urllib.request,urllib.error,uuid
ROOT=Path(__file__).resolve().parents[1]
FOLDER=ROOT/'.runtime/pipe-erp/instance'
spec=importlib.util.spec_from_file_location('pipe_manage',ROOT/'scripts/manage-standalone.py')
manager=importlib.util.module_from_spec(spec);spec.loader.exec_module(manager)
folder,state=manager.load_install(FOLDER)
assert folder==FOLDER.resolve() and state['port']==8190 and state['company']=='管材ERP验收企业'
BASE='http://127.0.0.1:8190/admin-api'
def sql(statement):return manager.sql(manager.command(folder,state,Path(state['release'])),statement)
class Api:
 def __init__(self,account=None):
  self.headers={'tenant-id':str(state['tenantId']),'Content-Type':'application/json'}
  if account:
   result=self.call('/system/auth/login',{k:account[k] for k in ('username','password')})
   self.user=result['userId'];self.headers['Authorization']='Bearer '+result['accessToken']
 def call(self,path,data=None,raw=False,method=None):
  req=urllib.request.Request(BASE+path,data=None if data is None else json.dumps(data,ensure_ascii=False).encode(),headers=self.headers,method=method)
  try:response=urllib.request.urlopen(req,timeout=100)
  except urllib.error.HTTPError as e:response=e
  result=json.load(response)
  if raw:return result
  if result.get('code')!=0:raise RuntimeError(path+': '+str(result.get('msg')))
  return result['data']
 def pipe(self,path,data=None,**kw):return self.call('/work/pipe/'+path,data,**kw)
 def download(self,path):return urllib.request.urlopen(urllib.request.Request(BASE+'/work/pipe/'+path,headers=self.headers),timeout=100).read()
 def upload(self,path,content,name):
  boundary=uuid.uuid4().hex;nl=b'\r\n'
  body=('--'+boundary).encode()+nl+('Content-Disposition: form-data; name="file"; filename="'+name+'"').encode()+nl+b'Content-Type: application/octet-stream'+nl+nl+content+nl+('--'+boundary+'--').encode()+nl
  req=urllib.request.Request(BASE+'/work/pipe/'+path,data=body,headers={**self.headers,'Content-Type':'multipart/form-data; boundary='+boundary})
  result=json.load(urllib.request.urlopen(req,timeout=100))
  if result.get('code')!=0:raise RuntimeError(str(result.get('msg')))
  return result['data']
def admin():return Api(json.loads((FOLDER/'bootstrap-admin.json').read_text('utf8')))
if __name__=='__main__':
 a=admin();info=a.call('/system/auth/get-permission-info')
 def tree(nodes,indent=''):
  for n in nodes:
   print(indent+str(n.get('id'))+' '+str(n.get('name'))+' '+str(n.get('path'))+' '+str(n.get('component','')))
   tree(n.get('children')or[],indent+'  ')
 tree(info.get('menus',[]))
