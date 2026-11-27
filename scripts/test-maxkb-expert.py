"""Verify an existing AI1 session really calls a MaxKB workflow through its registered tool."""
import json
import urllib.request
from work_api import Api,ROOT
api=Api()
expert=json.loads((ROOT/'.runtime/maxkb/expert.json').read_text(encoding='utf-8'))
session=api('/ai1/session/create-my',{'agentId':expert['agentId'],'title':'AI 应用联调 · 企业制度问答'})
request=urllib.request.Request(api.base+'/ai1/session/message/send-stream',headers=api.headers,data=json.dumps({'sessionId':session,'content':'请调用 askWorkKnowledge 查询：出差结束后几天内提交报销，需要哪些附件？请引用实际工具结果。'},ensure_ascii=False).encode())
with urllib.request.urlopen(request,timeout=240) as response:stream=response.read().decode()
(ROOT/'.runtime/maxkb/expert-stream.txt').write_text(stream,encoding='utf-8')
messages=api('/ai1/session/message/my-list?sessionId='+str(session))
calls=api('/work/ai/tool-calls?sessionId='+str(session))
answer=next(m for m in reversed(messages) if m['role']=='assistant')
assert answer['status']==1,answer.get('content')
assert any(c['toolName']=='askWorkKnowledge' and c['status']=='completed' for c in calls),calls
assert '10' in answer['content']
(ROOT/'.runtime/maxkb/expert-verification.json').write_text(json.dumps({'sessionId':session,'answer':answer['content'],'calls':calls},ensure_ascii=False,indent=2),encoding='utf-8')
print('PASS AI1 expert actually invoked askWorkKnowledge; session',session)
