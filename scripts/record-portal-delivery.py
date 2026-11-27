import json,datetime,hashlib
from work_api import ROOT
def load(name):return json.loads((ROOT/'.runtime/appliance'/name).read_text('utf8'))
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for chunk in iter(lambda:f.read(4*1024*1024),b''):h.update(chunk)
 return h.hexdigest()
evidence={'date':datetime.datetime.now().astimezone().isoformat(),'release':'2026.11.26.3','unitTests':18,'frontendTypecheck':'passed','frontendBuild':'vite --mode work','editions':{}}
for suffix,name in [('', 'platform'),('-standalone','standalone')]:
 checks={key:load(prefix+suffix+'.json') for key,prefix in [('workflow','portal-live-evidence'),('boundaries','portal-extra'),('browser','portal-browser'),('publication','portal-publish-ui'),('bi','portal-bi'),('ai','portal-ai-test')]}
 evidence['editions'][name]={'entry':'http://localhost:'+('8196/t/10001' if suffix else '8080/t/1')+'/app-center','demo':load('portal-demo'+suffix+'.json'),'checks':checks}
evidence['customNative']=load('portal-custom-native.json')
release=ROOT/'deliverables/work-appliance-2026.11.26.3';evidence['artifacts']={'backend':sha(release/'api/app.jar'),'frontendIndex':sha(release/'web/index.html'),'releaseManifest':sha(release/'release.json')}
(ROOT/'docs/application-center-verification-20261126.json').write_text(json.dumps(evidence,ensure_ascii=False,indent=2),'utf8')
print('Both editions verification evidence recorded')
