"""Real Harness scenarios, persisted state, idempotency, stop and caller boundary checks."""
import json,time,uuid
from work_api import Api,ROOT
admin=Api();demo=Api('demo');checks=[];records=[]
def check(name,condition=True):
    assert condition,name
    checks.append(name);print('PASS',name,flush=True)
def wait(api,id):
    until=time.monotonic()+320
    while time.monotonic()<until:
        task=api('/work/harness/tasks/'+id)
        if task['status'] not in ['queued','running','verifying','stopping']:return task
        time.sleep(2)
    raise TimeoutError('Harness task exceeded test limit')
status=admin('/work/harness/status')
check('real Harness runtime is ready',status['ready'] and status['engine']=='DeepSeek Harness')
for scenario in ['meeting','csv']:
    key=str(uuid.uuid4())
    task=admin('/work/harness/tasks',{'scenarioId':scenario,'requestKey':key,'note':''})
    duplicate=admin('/work/harness/tasks',{'scenarioId':scenario,'requestKey':key,'note':''})
    check(scenario+' duplicate submission returns same task',task['id']==duplicate['id'])
    check('another user cannot read '+scenario,demo('/work/harness/tasks/'+task['id'],raw=True)['code']!=0)
    check('unverified task cannot be accepted',admin('/work/harness/tasks/'+task['id']+'/action',{'action':'accept'},raw=True)['code']!=0)
    task=wait(admin,task['id']);records.append(task)
    (ROOT/'.runtime/harness-verification.json').write_text(json.dumps({'checks':checks,'tasks':records},ensure_ascii=False,indent=2),'utf8')
    check(scenario+' reaches human review',task['status']=='review')
    check(scenario+' tests initially fail',task['baseline']['failed']>0)
    check(scenario+' independent tests pass',task['verification']['ok'] and task['verification']['passed']==6 and task['verification']['testsUnchanged'])
    check(scenario+' actual tools and diff exist',task['toolCalls']>=3 and bool(task['diff']) and task['before']!=task['after'])
    check(scenario+' terminal Harness result persisted',bool(task['sessionId']) and bool(task['answer']))
    check(scenario+' never claims GitHub PR published',task['github']=={'configured':False,'published':False})
    accepted=admin('/work/harness/tasks/'+task['id']+'/action',{'action':'accept'})
    check(scenario+' human acceptance persists',accepted['status']=='accepted')

stopped=demo('/work/harness/tasks',{'scenarioId':'meeting','requestKey':str(uuid.uuid4()),'note':''})
demo('/work/harness/tasks/'+stopped['id']+'/action',{'action':'stop'})
stopped=wait(demo,stopped['id'])
check('stop terminates background job',stopped['status']=='stopped')
time.sleep(2)
check('stop cannot be overwritten by async completion',demo('/work/harness/tasks/'+stopped['id'])['status']=='stopped')
check('task lists remain user scoped',all(t['userId']==demo.user for t in demo('/work/harness/tasks')))
check('invalid scenario rejected',admin('/work/harness/tasks',{'scenarioId':'../private','requestKey':str(uuid.uuid4())},raw=True)['code']!=0)

foreign=json.loads((ROOT/'.runtime/tenant-demo.json').read_text('utf8'))['tenants'][0]
client=Api.__new__(Api);client.base=admin.base;client.headers={'Content-Type':'application/json','tenant-id':str(foreign['id'])}
login=client('/system/auth/login',{'username':foreign['username'],'password':foreign['password']});client.headers['Authorization']='Bearer '+login['accessToken']
check('unlicensed tenant cannot invoke Harness',client('/work/harness/status',raw=True)['code']!=0)
check('unlicensed tenant cannot read a foreign task',client('/work/harness/tasks/'+records[0]['id'],raw=True)['code']!=0)
(ROOT/'.runtime/harness-verification.json').write_text(json.dumps({'checks':checks,'tasks':records,'stoppedTask':stopped['id']},ensure_ascii=False,indent=2),'utf8')
print('PASS',len(checks),'Harness integration checks')
