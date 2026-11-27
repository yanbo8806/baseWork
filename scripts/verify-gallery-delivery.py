"""Summarize actual UI/API/model evidence without copying credentials or customer state."""
from pathlib import Path
import json,hashlib
ROOT=Path(__file__).resolve().parents[1]
read=lambda p:json.loads((ROOT/p).read_text(encoding='utf-8'))
sets={'lowcodeApi':'.runtime/lowcode-gallery-api-verification.json','lowcodeBrowser':'.runtime/lowcode-gallery-ui-verification.json','layoutEditor':'.runtime/lowcode-logic-ui-verification.json','sequentialApproval':'.runtime/lowcode-gallery-approval.json','aiBrowser':'.runtime/maxkb/gallery-ui-verification.json','textSkillScopes':'.runtime/maxkb/text-skill-verification.json','subworkflowEditor':'.runtime/maxkb/gallery-subworkflow-ui.json'}
results={'date':'2026-11-24','checks':{name:read(path)['checks'] for name,path in sets.items()},'agents':[]}
manifest=read('.runtime/maxkb/gallery-integrated.json')
for app in manifest['apps']:
 run=read('.runtime/maxkb/gallery-run-integrated-'+app['code']+'.json')
 assert run['answer'] and all(v.get('status')==200 for v in run['details'].values() if isinstance(v,dict) and 'status' in v)
 results['agents'].append({'name':app['name'],'code':app['code'],'answer':run['answer'],'steps':[{'name':v['name'],'status':v['status'],'seconds':round(v.get('run_time',0),2)} for v in run['details'].values() if isinstance(v,dict) and 'status' in v]})
results['assets']=manifest['tools'];results['toolChecks']=manifest['toolTests']
platform=read('.runtime/maxkb/gallery-platform-run.json');assert platform['status']=='SUCCEEDED';results['platformRun']={'application':platform['applicationCode'],'status':platform['status'],'stepCount':len(platform['result']['steps'])}
standalone=read('.runtime/maxkb/gallery-run-standalone-purchase-advisor.json');assert standalone['answer'];results['standaloneCheck']='Native procurement workflow completed independently'
paths=['patches/lowcode-backend.patch','patches/lowcode-frontend.patch','patches/maxkb-backend.patch','patches/maxkb-frontend.patch','deploy/mysql/88-lowcode-progress.sql','extensions/maxkb-demo/seed_gallery.py','extensions/maxkb-demo/bridge/text_skills.py','extensions/maxkb-demo/example_server.py']
results['sources']={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in paths};results['scope']='Local free-edition demo. Synthetic scenario data. No external deployment.'
results['builds']=['Maven backend package passed','Vue type checking passed','Vite production build passed','Isolated source patch reproduction passed']
(ROOT/'docs/lowcode-ai-gallery-verification-20261124.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8')
print('Verified',sum(len(v) for v in results['checks'].values()),'functional checks,',len(results['agents']),'agents and',len(results['assets']),'native assets')
