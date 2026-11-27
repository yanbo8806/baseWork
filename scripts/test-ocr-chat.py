"""Verify the registered assistant calls local OCR status, without sending document data externally."""
import json
import sys
import urllib.request
import http.client
import time
from work_api import Api,ROOT
sys.stdout.reconfigure(encoding='utf8')
api=Api('demo');agent=json.loads((ROOT/'.runtime/ocr-expert.json').read_text('utf8'))['id']
if '--resume' in sys.argv:
    sid=api('/ai1/session/my-list?agentId='+str(agent))[0]['id']
else:
    sid=api('/ai1/session/create-my',{'agentId':agent,'title':'OCR专家工具联动验收'})
    request=urllib.request.Request(api.base+'/ai1/session/message/send-stream',headers=api.headers,
        data=json.dumps({'sessionId':sid,'content':'请查询本地OCR服务是否已就绪，并给出图片转表格工作区入口。现在只查询状态，不读取任何识别任务或文档。'},ensure_ascii=False).encode('utf8'))
    try:
        with urllib.request.urlopen(request,timeout=190) as response:response.read()
    except (http.client.IncompleteRead,TimeoutError):
        print('Chat stream ended before persistence; checking stored answer without resubmitting.',flush=True)
for attempt in range(40):
    calls=api('/work/ai/tool-calls?sessionId='+str(sid));messages=api('/ai1/session/message/my-list?sessionId='+str(sid))
    answer=next((m for m in reversed(messages) if m['role']=='assistant'),{})
    if answer.get('content') and '/ai1/ocr' in answer['content']:break
    time.sleep(3)
assert any(c['toolName']=='queryOcrStatus' and c['status']=='completed' for c in calls),calls
assert not any(c['toolName']=='readOcrResult' for c in calls),calls
assert '/ai1/ocr' in answer['content'],answer['content']
(ROOT/'.runtime/ocr-chat-verification.json').write_text(json.dumps({'sessionId':sid,'answer':answer['content'],'tools':[c['toolName'] for c in calls]},ensure_ascii=False,indent=2),'utf8')
print('PASS native assistant called real OCR status and linked the upload workspace; no OCR document content sent. Streaming latency depends on the configured chat provider.')
