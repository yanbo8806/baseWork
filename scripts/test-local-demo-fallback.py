"""Validate a real answer through the native expert SSE endpoint and local model."""
import json
import sys
import time
import urllib.request
from work_api import Api, ROOT
sys.stdout.reconfigure(encoding='utf8')
api=Api(); config=json.loads((ROOT/'.runtime/local-demo-fallback.json').read_text('utf8'))
sid=int(sys.argv[1]) if len(sys.argv)>1 else api('/ai1/session/create-my',{'agentId':config['agentId'],'title':'11月20日演示预检 · 本地制度问答'})
started=time.monotonic()
request=urllib.request.Request(api.base+'/ai1/session/message/send-stream',headers=api.headers,data=json.dumps({'sessionId':sid,'content':'出差回来几天内报销？列出附件并注明依据，100字内。'},ensure_ascii=False).encode())
if len(sys.argv)==1:
    with urllib.request.urlopen(request,timeout=300) as response:
        for line in response:
            if time.monotonic()-started>300: raise TimeoutError('Local expert generation exceeded five minutes')
messages=api('/ai1/session/message/my-list?sessionId='+str(sid))
answer=next(item for item in reversed(messages) if item['role']=='assistant')
record={**config,'sessionId':sid,'reviewedSavedAnswer':len(sys.argv)>1,'seconds':round(time.monotonic()-started,1),'status':answer['status'],'answer':answer.get('content'),'url':config['url']+'&id='+str(sid)}
(ROOT/'.runtime/local-demo-fallback-verification.json').write_text(json.dumps(record,ensure_ascii=False,indent=2),'utf8')
assert answer['status']==1 and '7' in answer['content'] and all(term in answer['content'] for term in ['行程','发票','审批','依据']), record
print(json.dumps(record,ensure_ascii=False),flush=True)
