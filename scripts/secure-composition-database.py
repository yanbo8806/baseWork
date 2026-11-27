"""Keep raw business snapshots admin-only; grant project SQL through an isolated development schema."""
import json,http.cookiejar,urllib.request,subprocess,sys
from work_api import ROOT,Api
standalone='--standalone' in sys.argv
if standalone:
 folder=ROOT/'.runtime/appliance/isolated-install-20261125';state=json.loads((folder/'installation.json').read_text('utf8'));account=json.loads((folder/'bootstrap-admin.json').read_text('utf8'));values=json.loads((folder/'appliance-private.json').read_text('utf8'));origin='http://127.0.0.1:'+str(state['port']);headers={'tenant-id':str(state['tenantId']),'Content-Type':'application/json'}
 result=json.load(urllib.request.urlopen(urllib.request.Request(origin+'/admin-api/system/auth/login',data=json.dumps({k:account[k] for k in ['username','password']}).encode(),headers=headers)));headers['Authorization']='Bearer '+result['data']['accessToken'];password=values['compositionReader'];container=state['projectName']+'-project-db-1' if 'projectName' in state else 'work-private-97ee9f182f94-project-db-1'
else:
 api=Api();headers=api.headers;origin=api.base.removesuffix('/admin-api');folder=ROOT/'.runtime/appliance';password=json.loads((folder/'project-reader.json').read_text('utf8'))['password'];container='work-appliance-project-db-1'
path=folder/'connections.json';config=json.loads(path.read_text('utf8'));config['connections']['work-development-read']={'provider':'mysql','driver':'mysql8','name':'Work 项目开发库（只读）','configuration':{'host':'project-db','port':'3306','database':'work_development','url':'jdbc:mysql://project-db:3306/work_development?allowPublicKeyRetrieval=true&useSSL=false','user':'work_composition_reader','password':password},'save-password':True,'read-only':True};path.write_text(json.dumps(config,ensure_ascii=False,indent=2),'utf8')
cb=container.replace('-project-db-1','-cloudbeaver-1');remote='/opt/cloudbeaver/workspace/GlobalConfiguration/.dbeaver/data-sources.json'
raw=subprocess.check_output(['docker','exec',cb,'cat',remote]);current=json.loads(raw)
if 'work-development-read' not in current['connections']:
 (folder/'database-connections-before-composition.json').write_bytes(raw)
 current['connections']['work-development-read']=config['connections']['work-development-read'];staged=folder/'database-connections-composition.json';staged.write_text(json.dumps(current,ensure_ascii=False,indent=2),'utf8')
 subprocess.run(['docker','stop',cb],check=True,stdout=subprocess.DEVNULL)
 subprocess.run(['docker','cp',str(staged),cb+':'+remote],check=True)
 subprocess.run(['docker','start',cb],check=True,stdout=subprocess.DEVNULL)
jar=http.cookiejar.CookieJar();opener=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar));opener.open(urllib.request.Request(origin+'/admin-api/work/workspace/tool-session',data=b'{}',headers=headers)).read()
def gql(query):
 r=json.load(opener.open(urllib.request.Request(origin+'/workspace/database/api/gql',data=json.dumps({'query':query}).encode(),headers={'Content-Type':'application/json'})))
 if r.get('errors'):raise RuntimeError('Database authorization update failed: '+str(r['errors'][0].get('message')))
 return r['data']
import time
for _ in range(40):
 try:gql('mutation {openSession(defaultLocale:"zh") {locale}}');break
 except Exception:time.sleep(2)
else:raise RuntimeError('Database workspace startup timed out')
# Administration can still inspect all snapshots. Ordinary SQL authors use the BI gateway for scoped business SQL.
gql('{deleteConnectionsAccess(projectId:"g_GlobalConfiguration",connectionIds:["work-projects"],subjects:["work_developers","work_analysts"])}')
connections=gql('{userConnections {id name}}')['userConnections'];reader=next((c for c in connections if c['name']=='Work 项目开发库（只读）'),None)
if not reader:raise RuntimeError('Read-only development connection missing after restart')
gql('{deleteConnectionsAccess(projectId:"g_GlobalConfiguration",connectionIds:['+json.dumps(reader['id'])+'],subjects:["work_developers","work_analysts"])}')
gql('{addConnectionsAccess(projectId:"g_GlobalConfiguration",connectionIds:['+json.dumps(reader['id'])+'],subjects:["work_developers","work_analysts"])}')
# On next startup the same safe read-only connection exists; keep existing persisted IDs.
path=folder/'connections.json';config=json.loads(path.read_text('utf8'));config['connections']['work-development-read']={'provider':'mysql','driver':'mysql8','name':'Work 项目开发库（只读）','configuration':{'host':'project-db','port':'3306','database':'work_development','url':'jdbc:mysql://project-db:3306/work_development?allowPublicKeyRetrieval=true&useSSL=false','user':'work_composition_reader','password':password},'save-password':True,'read-only':True};path.write_text(json.dumps(config,ensure_ascii=False,indent=2),'utf8')
print('Database development SQL available; application snapshots restricted to administrators')
