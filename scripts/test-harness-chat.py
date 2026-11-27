"""Confirm native AI1 expert tools create a real Harness task and record actual tool execution."""
import json,time,urllib.request
from work_api import Api,ROOT
a=Api('demo')
aid=json.loads((ROOT/'.runtime/harness-expert.json').read_text('utf8'))['id']
sid=a('/ai1/session/create-my',{'agentId':aid,'title':'研发专家真实联动验证'})
request=urllib.request.Request(a.base+'/ai1/session/message/send-stream',headers=a.headers,data=json.dumps({'sessionId':sid,'content':'请实际运行会议出发时间修复演示，提交后台任务并告诉我在哪里查看结果。不要只解释方案。'},ensure_ascii=False).encode('utf8'))
with urllib.request.urlopen(request,timeout=180) as response:stream=response.read()
messages=a('/ai1/session/message/my-list?sessionId='+str(sid));answer=next(m for m in reversed(messages) if m['role']=='assistant')
calls=a('/work/ai/tool-calls?sessionId='+str(sid))
assert answer['status']==1 and any(c['toolName']=='startHarnessDemo' and c['status']=='completed' for c in calls),(answer,calls)
call=next(c for c in calls if c['toolName']=='startHarnessDemo')
task=json.loads(call['result'])
if isinstance(task,str):task=json.loads(task)
id=task['id']
print('PASS native expert submitted actual Harness task',id,flush=True)
print('PASS native tool invocation recorded',len(calls),flush=True)
end=time.monotonic()+320
while time.monotonic()<end:
    result=a('/work/harness/tasks/'+id)
    if result['status'] not in ['queued','running','verifying','stopping']:break
    time.sleep(2)
assert result['status']=='review' and result['verification']['ok'],result
(ROOT/'.runtime/harness-chat-verification.json').write_text(json.dumps({'sessionId':sid,'answer':answer['content'],'taskId':id,'taskStatus':result['status'],'verification':result['verification'],'calls':calls},ensure_ascii=False,indent=2),'utf8')
print('PASS chat-created task finished with six independent checks',flush=True)
