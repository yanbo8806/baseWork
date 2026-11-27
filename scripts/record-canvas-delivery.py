import json,datetime,hashlib,subprocess
from work_api import ROOT
folder=ROOT/'.runtime/appliance'
def load(name):return json.loads((folder/name).read_text('utf8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
release=ROOT/'deliverables/work-appliance-2026.11.26.7';manifest=json.loads((release/'release.json').read_text('utf8'));install=load('isolated-install-20261125/installation.json');assert install['version']==manifest['version'] and install['status']=='ready'
assert not (folder/'canvas-typecheck-v7.log').read_text('utf8').strip()
out={'version':manifest['version'],'date':datetime.datetime.now().astimezone().isoformat(),'unitTests':18,'frontendBuild':'vite --mode work','typecheck':'passed','editions':{}}
for suffix,edition in [('', 'platform'),('-standalone','independent')]:
 out['editions'][edition]={key:load('canvas-'+key+suffix+'.json') for key in ['lifecycle','forms','database','bi','research','flow','concurrency','preservation','custom-native','ai-runtime']}
 rec=load('canvas-video'+suffix+'/recording.json');assert not rec['errors'];out['editions'][edition]['browser']={'checks':rec['checks'],'shots':list(rec['shots']),'errors':rec['errors']};out['editions'][edition]['demo']=load('canvas-demo'+suffix+'.json')
out['public']=load('canvas-public.json');out['artifacts']={'jar':sha(release/'api/app.jar'),'frontend':sha(release/'web/index.html'),'manifest':sha(release/'release.json')}
out['recovery']={'independentReport':'First workflow report attempt failed; retried report generation and the failed workflow step. Final workflow and report completed; approved grade update was not repeated.'}
assert out['artifacts']['frontend']==sha(ROOT/'app/yudao-ui-admin-vue3/dist/index.html')
out['health']={n:subprocess.check_output(['docker','inspect','--format','{{.State.Health.Status}}',n],text=True).strip() for n in ['work-workbench-api-1','work-workbench-web-1','work-private-97ee9f182f94-api-1','work-private-97ee9f182f94-web-1']};assert set(out['health'].values())=={'healthy'}
(ROOT/'docs/inline-workspace-verification-20261126.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),'utf8');print('Complete new-business validation recorded')
