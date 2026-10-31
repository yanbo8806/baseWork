from work_api import Api,ROOT,sql
import json,time,urllib.request
api=Api('demo')
facts={
    'customers':int(sql(f'SELECT COUNT(*) FROM crm_customer WHERE tenant_id=1 AND deleted=0 AND owner_user_id={api.user}').strip()),
    'opportunities':int(sql(f'SELECT COUNT(*) FROM crm_business WHERE tenant_id=1 AND deleted=0 AND owner_user_id={api.user}').strip()),
}
results=[]
for agent,question in [(1,'调用业务工具，列出我能查看的客户数、商机数。只回答两项，不超过50字。'),(3,'调用设备工具，当前在线设备总数是多少？只回答总数和数据来源。')]:
    sid=api('/ai1/session/create-my',{'agentId':agent,'title':'交付验证 · 普通账号工具范围'})
    request=urllib.request.Request(api.base+'/ai1/session/message/send-stream',headers=api.headers,data=json.dumps({'sessionId':sid,'content':question},ensure_ascii=False).encode())
    with urllib.request.urlopen(request,timeout=210) as response:
        body=response.read()
    messages=api('/ai1/session/message/my-list?sessionId='+str(sid))
    answer=next(m for m in reversed(messages) if m['role']=='assistant')
    assert answer['status']==1 and answer['content'],answer
    if agent==1:
        assert str(facts['customers']) in answer['content'] and str(facts['opportunities']) in answer['content'],answer
        assert '晨星科技' not in answer['content'] and '青禾制造' not in answer['content'],answer
    else:assert '25' in answer['content'],answer
    results.append({'agentId':agent,'sessionId':sid,'expectedOwnedFacts':facts if agent==1 else None,'answer':answer['content']})
    print('PASS',agent,answer['content'],flush=True)
(ROOT/'.runtime/native-expert-scope.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),'utf8')
