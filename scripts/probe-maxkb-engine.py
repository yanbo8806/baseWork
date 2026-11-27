"""Run a real model through the authenticated demo bridge, without printing keys."""
import json
import sys
import time
import uuid
import urllib.request
import urllib.error
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
edition=sys.argv[1] if len(sys.argv)>1 else 'standalone'
port=8198 if edition=='kit' else 8188 if edition=='standalone' else 8189
private_path=ROOT/'.runtime/maxkb/kit-check/private-config.json' if edition=='kit' else ROOT/f'.runtime/maxkb/{edition}-private.json'
private=json.loads(private_path.read_text('utf-8'))
request=urllib.request.Request(f'http://127.0.0.1:{port}/work-api/run',data=json.dumps({
    'runId':str(uuid.uuid4()),'tenant':1,'user':1,'app':'knowledge','message':'出差报销应在几天内提交，需要哪些材料？'}).encode(),
    headers={'Content-Type':'application/json','Authorization':'Bearer '+private['bridgeSecret']})
start=time.monotonic()
try:
    with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(request,timeout=180) as response: result=json.load(response)
except urllib.error.HTTPError as error:
    print(error.read().decode());raise SystemExit(1)
(ROOT/f'.runtime/maxkb/{edition}-engine-probe.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'seconds':round(time.monotonic()-start,1),'answer':result.get('answer'),'steps':result.get('steps'),'citations':len(result.get('citations',[]))},ensure_ascii=False))
