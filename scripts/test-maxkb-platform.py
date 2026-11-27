"""Real engine + business integration, access boundaries and confirmation idempotency."""
import json
import time
import uuid
from datetime import datetime,timedelta
from work_api import Api,ROOT,sql,quote
api=Api();demo=Api('demo');checks=[];runs=[]
def check(name,condition=True):
    assert condition,name
    checks.append(name);print('PASS',name,flush=True)
def wait(account,run):
    for _ in range(100):
        if run['status'] not in ('QUEUED','RUNNING'):break
        time.sleep(2);run=account('/work/ai-studio/runs/'+run['id'])
    runs.append(run)
    (ROOT/'.runtime/maxkb/platform-runs.json').write_text(json.dumps(runs,ensure_ascii=False,indent=2,default=str),encoding='utf-8')
    check(run['applicationCode']+' completes in real engine',run['status'] in ('SUCCEEDED','WAITING_CONFIRMATION'))
    return run
boot=api('/work/ai-studio/bootstrap')
check('three platform apps enabled',boot['configured'] and len(boot['applications'])==3 and all(a['enabled'] for a in boot['applications']))
check('demo employee sees the app directory',len(demo('/work/ai-studio/bootstrap')['applications'])==3)
check('demo employee cannot configure engine',demo('/work/ai-studio/config',{'baseUrl':'http://invalid','key':'test'},method='PUT',raw=True)['code']==403)
check('untrusted callback denied',api('/work/ai-studio-connector',{},raw=True)['code']==403)
key=uuid.uuid4().hex
run=api('/work/ai-studio/applications/knowledge/runs',{'message':'出差报销应在几天内提交？需要哪些材料？','requestKey':key})
again=api('/work/ai-studio/applications/knowledge/runs',{'message':'出差报销应在几天内提交？需要哪些材料？','requestKey':key})
check('repeat submit maps to the same run',again['id']==run['id'])
check('different input cannot reuse request key',api('/work/ai-studio/applications/knowledge/runs',{'message':'改了问题','requestKey':key},raw=True)['code']==409)
knowledge=wait(api,run)
check('knowledge answer uses retrieved documents',len(knowledge['result']['citations'])>0 and '10' in knowledge['result']['answer'])
check('employee cannot read administrator run',demo('/work/ai-studio/runs/'+run['id'],raw=True)['code']==403)
sales=wait(api,api('/work/ai-studio/applications/sales/runs',{'message':'请根据真实数据列出客户数、商机数、订单金额和三项建议。','requestKey':uuid.uuid4().hex}))
check('sales workflow really calls the Work connector',bool(sales['connectorCalledAt']))
customer=boot['customers'][0]
before=int(sql('SELECT COUNT(*) FROM crm_follow_up_record WHERE tenant_id=1 AND biz_type=2 AND biz_id='+str(customer['id'])).strip())
follow=wait(api,api('/work/ai-studio/applications/followup/runs',{'message':'【AI工作台联调演示】客户希望试用20套设备，下周提供报价和安装方案，联系人姓名待补充。','customerId':customer['id'],'requestKey':uuid.uuid4().hex}))
check('followup uses real customer connector',bool(follow['connectorCalledAt']))
check('generating draft does not write CRM',int(sql('SELECT COUNT(*) FROM crm_follow_up_record WHERE tenant_id=1 AND biz_type=2 AND biz_id='+str(customer['id'])).strip())==before)
payload={'content':'【AI工作台联调演示，经人工确认】'+follow['result']['answer'][:1400],'nextTime':(datetime.now()+timedelta(days=3)).strftime('%Y-%m-%dT%H:%M:%S')}
result=api('/work/ai-studio/runs/'+follow['id']+'/confirm',payload)
repeated=api('/work/ai-studio/runs/'+follow['id']+'/confirm',payload)
check('confirmation writes once and repeat returns same id',result['followupId']==repeated['followupId'] and repeated['replayed'])
check('exactly one CRM followup created',int(sql('SELECT COUNT(*) FROM crm_follow_up_record WHERE tenant_id=1 AND biz_type=2 AND biz_id='+str(customer['id'])).strip())==before+1)
check('confirmed run reports actual CRM id',api('/work/ai-studio/runs/'+follow['id'])['followupId']==result['followupId'])
check('invalid customer denied before model execution',api('/work/ai-studio/applications/followup/runs',{'message':'test','customerId':999999999,'requestKey':uuid.uuid4().hex},raw=True)['code']==403)
old=api.headers['tenant-id'];api.headers['tenant-id']='162'
try:check('changing tenant header cannot access a run',api('/work/ai-studio/runs/'+follow['id'],raw=True)['code']==403)
finally:api.headers['tenant-id']=old
check('secrets and callback tickets absent in public responses',all('ticket_hash' not in json.dumps(r) and 'bridgeSecret' not in json.dumps(r) for r in runs))
(ROOT/'.runtime/maxkb/platform-verification.json').write_text(json.dumps({'checks':checks,'runIds':[r['id'] for r in runs],'crmFollowupId':result['followupId']},ensure_ascii=False,indent=2),encoding='utf-8')
