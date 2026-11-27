"""One real platform run proves the new app is wired through authentication and history."""
import json,time
from work_api import Api,ROOT
api=Api();data=api('/work/ai-studio/bootstrap');app=next(a for a in data['applications'] if a['code']=='service-advisor');assert app['enabled']
import uuid
run=api('/work/ai-studio/applications/service-advisor/runs',{'message':app['prompt'],'requestKey':uuid.uuid4().hex})
deadline=time.monotonic()+360
while run['status'] in ('QUEUED','RUNNING') and time.monotonic()<deadline:
 time.sleep(2);run=api('/work/ai-studio/runs/'+run['id'])
assert run['status']=='SUCCEEDED',run.get('error')
assert run['result']['answer'] and len(run['result']['steps'])>=3
(ROOT/'.runtime/maxkb/gallery-platform-run.json').write_text(json.dumps(run,ensure_ascii=False,indent=2),encoding='utf-8')
print('PASS new agent runs through platform auth, job queue and persisted execution history')
