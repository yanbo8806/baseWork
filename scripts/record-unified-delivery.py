import json,datetime,hashlib,subprocess
from work_api import ROOT
def load(name):return json.loads((ROOT/'.runtime/appliance'/name).read_text('utf8'))
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for chunk in iter(lambda:f.read(4*1024*1024),b''):h.update(chunk)
 return h.hexdigest()
release=ROOT/'deliverables/work-appliance-2026.11.26.4'
manifest=json.loads((release/'release.json').read_text('utf8'))
install=load('isolated-install-20261125/installation.json')
assert install['version']==manifest['version'] and install['status']=='ready'
assert not (ROOT/'.runtime/appliance/unified-typecheck-final.log').read_text('utf8').strip()
e={'date':datetime.datetime.now().astimezone().isoformat(),'release':manifest['version'],'unitTests':18,'frontendTypecheck':'passed','frontendBuild':'vite --mode work','editions':{}}
for suffix,edition in [('', 'platform'),('-standalone','standalone')]:
 e['editions'][edition]={'api':load('unified-api'+suffix+'.json'),'browser':load('unified-browser'+('-public' if not suffix else suffix)+'.json'),'inbox':load('unified-inbox'+suffix+'.json'),'roles':load('portal-browser'+suffix+'.json')}
e['platformAiDraft']=load('unified-ai.json');e['platformWorkflow']=load('unified-flow.json')
e['artifacts']={'jar':sha(release/'api/app.jar'),'frontendIndex':sha(release/'web/index.html'),'manifest':sha(release/'release.json')}
assert e['artifacts']['jar']==sha(ROOT/'app/yudao/yudao-server/target/yudao-server.jar')
assert e['artifacts']['frontendIndex']==sha(ROOT/'app/yudao-ui-admin-vue3/dist/index.html')
for name in ['work-workbench-api-1','work-workbench-web-1','work-private-97ee9f182f94-api-1','work-private-97ee9f182f94-web-1']:
 status=subprocess.check_output(['docker','inspect','--format','{{.State.Health.Status}}',name],text=True).strip();assert status=='healthy',(name,status)
e['health']='Both edition API and gateway containers healthy'
e['limits']=['Advanced AI visual authoring uses a dedicated SSO window','BI/database/form native editors retain their specialist interfaces','Lightweight source/check/dataset operations keep the existing 2000-row limit','BI receives business rows about every 30 seconds and newly published datasets about every 60 seconds']
(ROOT/'docs/unified-workspace-verification-20261126.json').write_text(json.dumps(e,ensure_ascii=False,indent=2),'utf8')
print('Verified unified workspace delivery',manifest['version'])
