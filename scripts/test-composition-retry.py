"""Fail a deterministic step, repair input, retry cursor, and ensure import wasn't duplicated."""
import json,uuid,time
from work_api import Api,ROOT
a=Api();e=json.loads((ROOT/'.runtime/appliance/composition-flow-guards.json').read_text('utf8'));base='/work/workspace/apps/'+e['appId'];source=next(s for s in a(base+'/sources') if s['name']=='测试输入')['id'];record=a(base+'/entities/input/rows',{'employee_no':'RETRY-'+uuid.uuid4().hex[:6],'grade':'P4'});flow=a(base+'/flows',{'name':'失败步骤重试验证','enabled':True,'definition':{'trigger':{'type':'MANUAL'},'steps':[{'type':'IMPORT','sourceId':source,'entity':'applications','mapping':[{'target':'employee_no','source':'employee_no'},{'target':'grade','source':'grade'}]},{'type':'APPROVAL','approvers':[a.user]},{'type':'UPDATE','entity':'employees','matchField':'employee_no','inputField':'employee_no','mapping':[{'target':'grade','source':'grade'}]}]}});r=a(base+'/flows/'+flow['id']+'/runs',{'recordKey':record['id'],'requestKey':'retry_'+uuid.uuid4().hex})
def wait(states):
 end=time.monotonic()+120
 while time.monotonic()<end:
  row=a(base+'/flow-runs/'+r['id'])
  if row['state'] in states:return row
  time.sleep(2)
 raise AssertionError('Retry run timeout')
failed=wait({'FAILED'});assert failed['cursor_step']==1;imported=failed['result']['rowId'];target=a(base+'/entities/employees/rows',{'employee_no':record['employee_no'],'grade':'P3'});a(base+'/flow-runs/'+r['id']+'/control',{'action':'RETRY'});waiting=wait({'WAITING_APPROVAL'});assert waiting['result']['rowId']==imported;task=next(t for t in a('/work/workspace/flow-inbox') if t['id']==r['id']);a('/work/workspace/flow-inbox/'+task['taskId'],{'approve':True,'reason':'修复匹配档案后验证从未完成步骤继续'});done=wait({'COMPLETED'});rows=a(base+'/entities/applications/rows')['items'];assert len([x for x in rows if x['employee_no']==record['employee_no']])==1;assert next(x for x in a(base+'/entities/employees/rows')['items'] if x['id']==target['id'])['grade']=='P4';(ROOT/'.runtime/appliance/composition-retry.json').write_text(json.dumps({'runId':r['id'],'checks':['Failed approval plan retried after target repair','Import record reused, one approved update, completed cursor']},ensure_ascii=False,indent=2),'utf8');print('PASS retry without duplicate import or write',flush=True)
