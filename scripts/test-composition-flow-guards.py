"""Exercise real native approval, version conflicts, revocation and idempotency with isolated fixtures."""
import json,uuid,time,copy
from work_api import Api,ROOT
a=Api();demo=Api('demo');checks=[];tag=uuid.uuid4().hex[:8]
app=a('/work/workspace/apps',{'name':'联动边界验证 '+tag})['id'];base='/work/workspace/apps/'+app
fields=[{'key':'employee_no','label':'工号','type':'text','required':True},{'key':'grade','label':'职级','type':'text','required':True}]
schema=a(base+'/model');schema=a(base+'/model',{'revision':schema['revision'],'definition':{'entities':[{'key':e,'name':n,'fields':fields,'approval':{'enabled':False}} for e,n in [('input','输入'),('applications','申请'),('employees','档案')]],'pages':[]}},'PUT');a(base+'/model/publish',{'revision':schema['revision']})
src=a(base+'/sources',{'name':'测试输入','kind':'WORKSPACE','definition':{'appId':app,'entity':'input'}})['id']
def check(n,v=True):assert v,n;checks.append(n);print('PASS',n,flush=True)
def wait(rid,states,seconds=120):
 end=time.monotonic()+seconds
 while time.monotonic()<end:
  r=a(base+'/flow-runs/'+rid)
  if r['state'] in states:return r
  if r['state']=='FAILED':raise AssertionError(r.get('error_message'))
  time.sleep(2)
 raise AssertionError('Timed out waiting '+str(states))
def fixture(label,approver=None,actor=None):
 employee=a(base+'/entities/employees/rows',{'employee_no':label,'grade':'P3'})
 source=a(base+'/entities/input/rows',{'employee_no':label,'grade':'P4'})
 steps=[{'type':'IMPORT','sourceId':src,'entity':'applications','mapping':[{'target':f,'source':f} for f in ['employee_no','grade']]},{'type':'APPROVAL','approvers':[approver or a.user]},{'type':'UPDATE','entity':'employees','matchField':'employee_no','inputField':'employee_no','mapping':[{'target':'grade','source':'grade'}]}]
 flow=a(base+'/flows',{'name':'验证 '+label,'enabled':True,'definition':{'steps':steps,'trigger':{'type':'MANUAL'}}})['id'];payload={'recordKey':source['id'],'requestKey':'guard_'+uuid.uuid4().hex};api=actor or a;r=api(base+'/flows/'+flow+'/runs',payload)
 check(label+' duplicate run uses same id',api(base+'/flows/'+flow+'/runs',payload)['id']==r['id'])
 return employee,source,flow,r['id']
def decide(rid,approve,actor=None):
 api=actor or a;t=next(t for t in api('/work/workspace/flow-inbox') if t['id']==rid);api('/work/workspace/flow-inbox/'+t['taskId'],{'approve':approve,'reason':'自动验证：'+('批准' if approve else '驳回')})
def row(id):return next(x for x in a(base+'/entities/employees/rows')['items'] if x['id']==id)
employee,_,_,rid=fixture('REJECT');wait(rid,{'WAITING_APPROVAL'});check('No update before approval',row(employee['id'])['grade']=='P3');decide(rid,False);wait(rid,{'REJECTED'});check('Rejected flow never updates grade',row(employee['id'])['grade']=='P3')
employee,_,_,rid=fixture('STALE');wait(rid,{'WAITING_APPROVAL'});v=row(employee['id']);a(base+'/entities/employees/rows/'+v['id'],{'employee_no':v['employee_no'],'grade':'P5','revision':v['revision']},'PUT');decide(rid,True);wait(rid,{'FAILED'});check('Concurrent target edit stops approved write',row(employee['id'])['grade']=='P5')
employee,_,_,rid=fixture('CHANGED');r=wait(rid,{'WAITING_APPROVAL'});v=next(x for x in a(base+'/entities/applications/rows')['items'] if x['id']==r['result']['rowId']);a(base+'/entities/applications/rows/'+v['id'],{'employee_no':v['employee_no'],'grade':'P9','revision':v['revision']},'PUT');decide(rid,True);wait(rid,{'FAILED'});check('Changed application stops approved write',row(employee['id'])['grade']=='P3')
a(base+'/members/'+str(demo.user),{'role':'EDITOR','rowScope':'ALL'},'PUT');employee,_,_,rid=fixture('REVOKED',a.user,demo);wait(rid,{'WAITING_APPROVAL'});a(base+'/members/'+str(demo.user),{'role':'REMOVE','rowScope':'ALL'},'PUT');wait(rid,{'FAILED'});check('Revoked initiator stops pending workflow',row(employee['id'])['grade']=='P3')
a(base+'/members/'+str(demo.user),{'role':'VIEWER','rowScope':'ALL'},'PUT');employee,_,_,rid=fixture('REVIEWER',demo.user);wait(rid,{'WAITING_APPROVAL'});check('Authorized reviewer sees concrete write plan',any(t['id']==rid and t['result']['writePlan'] for t in demo('/work/workspace/flow-inbox')));a(base+'/members/'+str(demo.user),{'role':'REMOVE','rowScope':'ALL'},'PUT');check('Revoked reviewer cannot see inbox evidence',not any(t['id']==rid for t in demo('/work/workspace/flow-inbox')))
# Restore reviewer to finish this test's own approval instance.
a(base+'/members/'+str(demo.user),{'role':'VIEWER','rowScope':'ALL'},'PUT');decide(rid,False,demo);wait(rid,{'REJECTED'});a(base+'/members/'+str(demo.user),{'role':'REMOVE','rowScope':'ALL'},'PUT')
(ROOT/'.runtime/appliance/composition-flow-guards.json').write_text(json.dumps({'appId':app,'checks':checks},ensure_ascii=False,indent=2),'utf8')
