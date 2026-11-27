"""Probe only the configured local model credential; never print credentials or model payloads."""
import json
import sys
import time
import urllib.request
import urllib.error
from pathlib import Path
from urllib.parse import urlparse

root = Path(__file__).resolve().parents[1]
values = dict(line.split('=', 1) for line in (root / 'deploy/.env').read_text('utf8').splitlines() if '=' in line and not line.lstrip().startswith('#'))
headers = {'Authorization': 'Bearer ' + values.get('WORK_AI_API_KEY', '').strip().strip('"').strip("'")}
configured = values['WORK_AI_BASE_URL'].strip().strip('"').strip("'")
host = urlparse(configured)
targets = [configured.replace('host.docker.internal', '127.0.0.1')] if host.hostname == 'host.docker.internal' else [configured]
if values.get('WORK_AI_IPV6_UPSTREAM_PORT'):
    targets.append('http://[::1]:'+values['WORK_AI_IPV6_UPSTREAM_PORT']+'/v1')
opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
results = []
for target in targets:
    try:
        request = urllib.request.Request(target.rstrip('/') + '/models', headers=headers)
        with opener.open(request, timeout=12) as response:
            data = json.load(response)
            names = [row.get('id') for row in data.get('data', [])]
            result = {'url': target, 'status': response.status, 'configuredModelAvailable': values['WORK_AI_MODEL'] in names, 'modelCount': len(names)}
    except urllib.error.HTTPError as error:
        result = {'url': target, 'status': error.code}
    except Exception as error:
        result = {'url': target, 'errorType': type(error).__name__, 'reason': str(getattr(error, 'reason', '')).split(':')[0]}
    results.append(result)
    print(json.dumps(result), flush=True)
if "--chat" in sys.argv:
    target = configured.replace("host.docker.internal", "127.0.0.1")
    started = time.monotonic()
    try:
        payload = {"model":values["WORK_AI_MODEL"],"messages":[{"role":"user","content":"Reply OK."}],"max_tokens":16,"stream":False}
        request = urllib.request.Request(target.rstrip("/")+"/chat/completions",headers={**headers,"Content-Type":"application/json"},data=json.dumps(payload).encode())
        with opener.open(request,timeout=90) as response:
            data=json.load(response)
            result={"operation":"chat","status":response.status,"model":data.get("model"),"hasReply":bool(data.get("choices")),"seconds":round(time.monotonic()-started,1)}
    except urllib.error.HTTPError as error:
        try:
            raw=json.load(error); detail=raw.get("error",raw)
            message=detail.get("message","") if isinstance(detail,dict) else str(detail)
            message=message.replace(values.get("WORK_AI_API_KEY",""),"[redacted]") if values.get("WORK_AI_API_KEY") else message
        except Exception:
            message="non-JSON provider error"
        result={"operation":"chat","status":error.code,"message":message[:500]}
    except Exception as error:
        result={"operation":"chat","errorType":type(error).__name__}
    results.append(result); print(json.dumps(result),flush=True)
(root / '.runtime/demo-model-readiness.json').write_text(json.dumps(results, indent=2), 'utf8')
