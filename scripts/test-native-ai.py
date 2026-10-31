"""Exercise real RAG and native SSE generation with saved deployment credentials."""
from work_api import Api,ROOT
import json,time,urllib.request,urllib.parse
api=Api()
config=json.loads((ROOT/'.runtime/native-ai.json').read_text('utf8'))
results=[]
for name,question,expected in [('制度问答专家','出差预算超过 5000 元如何审批，报销需要什么材料？','财务'),('经营分析专家','请用工具查询当前可见客户和订单统计。仅给出真实客户数、商机数、订单数和金额，不超过 150 字。','')]:
    aid=next(a['id'] for a in config['agents'] if a['name']==name)
    session=api('/ai1/session/create-my',{'agentId':aid,'title':'交付验证 · '+name})
    request=urllib.request.Request(api.base+'/ai1/session/message/send-stream',headers=api.headers,
        data=json.dumps({'sessionId':session,'content':question},ensure_ascii=False).encode())
    start=time.time();events=[]
    with urllib.request.urlopen(request,timeout=210) as response:
        for line in response:
            text=line.decode('utf8').strip()
            if text:events.append(text)
            if time.time()-start>210:raise TimeoutError('Native session exceeded verification deadline')
    (ROOT/f'.runtime/logs/native-ai-stream-{aid}.txt').write_text('\n'.join(events),'utf8')
    messages=api('/ai1/session/message/my-list?sessionId='+str(session))
    answer=next((m for m in reversed(messages) if m['role']=='assistant'),None)
    assert answer and answer.get('content'),messages
    if expected:assert expected in answer['content'],answer
    result={'agent':name,'sessionId':session,'seconds':round(time.time()-start,1),'status':answer['status'],'answer':answer['content']}
    results.append(result);print(json.dumps(result,ensure_ascii=False),flush=True)
(ROOT/'.runtime/native-ai-verification.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),'utf8')
