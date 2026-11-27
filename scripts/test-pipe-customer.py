"""Customer gap checks: actual training, workflow and isolated external-file exchange."""
from pathlib import Path
import importlib.util,json,uuid,time,io,zipfile
from datetime import date
spec=importlib.util.spec_from_file_location('client',Path(__file__).with_name('pipe-customer-client.py'));c=importlib.util.module_from_spec(spec);spec.loader.exec_module(c)
a=c.admin();qa=json.loads((c.ROOT/'.runtime/pipe-erp/qa-accounts.json').read_text('utf8'));w=c.Api(qa['worker']);checks=[];suffix=uuid.uuid4().hex[:8]
def check(name,ok=True):assert ok,name;checks.append(name);print('PASS '+name,flush=True)
check('Published release includes strict GPS validation',w.pipe('attendance',{'latitude':31.2304,'longitude':121.4737},raw=True)['code']!=0)
check('Server rejects poor GPS accuracy',w.pipe('attendance',{'latitude':31.2304,'longitude':121.4737,'accuracy':151},raw=True)['code']!=0)
course={'title':'演示·挤出岗位技能'+suffix,'courseType':'SKILL','roleName':'挤出操作工','version':'1.0','content':'开机前检查冷却水、模具和防护装置。发现壁厚异常应隔离并报告。','passScore':80,'questions':[{'id':'q1','prompt':'壁厚异常如何处理？','options':['隔离并报告','继续发货'],'correct':0}]}
check('Skill course requires a job',a.pipe('courses',{**course,'roleName':''},raw=True)['code']!=0)
course_id=a.pipe('courses',course);a.pipe('courses/'+course_id+'/publish',{});a.pipe('courses/'+course_id+'/assign',{'employeeIds':[qa['worker']['employeeId']],'dueDate':str(date.today())})
detail=w.pipe('courses/'+course_id);check('Skill category and job are persisted',detail['courseType']=='SKILL' and detail['roleName']=='挤出操作工');check('Student does not receive answer key','correct' not in detail['questions'][0])
w.pipe('courses/'+course_id+'/learn',{'complete':False});w.pipe('courses/'+course_id+'/learn',{'complete':True});exam=w.pipe('courses/'+course_id+'/exam',{'answers':{'q1':0},'requestKey':uuid.uuid4().hex})
check('Actual skill exam is graded and recorded',exam['passed'] and exam['score']==100 and any(r['courseId']==course_id and r['score']==100 for r in a.pipe('training-records')))
flows=a.pipe('setup/flows')
if not flows['pipe_purchase_approval']['configured']:a.pipe('setup/purchase-flow',{'reviewerUserId':a.user})
check('Purchase flow is published',a.pipe('setup/flows')['pipe_purchase_approval']['deployed'])
check('Existing flow cannot be silently overwritten',a.pipe('setup/purchase-flow',{'reviewerUserId':a.user},raw=True)['code']!=0)
boot=a.pipe('bootstrap');supplier=boot['suppliers'][0]['id'];product=qa['products']['raw']
contract=a.pipe('contracts',{'supplierId':supplier,'contractNo':'演示-审批合同-'+suffix,'validFrom':str(date.today()),'validTo':'2099-12-31','items':[{'productId':product,'unitPrice':5,'taxPercent':13}]});a.pipe('contracts/'+contract+'/approve',{})
purchase=a.pipe('purchases',{'contractId':contract,'freight':10,'items':[{'productId':product,'quantity':10}],'requestKey':uuid.uuid4().hex,'remark':'客户需求修正：真实采购审批测试'})
instance=a.pipe('purchases/'+str(purchase)+'/submit',{});check('Submitting purchase starts Flowable',bool(instance))
check('Duplicate submission reuses the same instance',a.pipe('purchases/'+str(purchase)+'/submit',{})==instance)
detail=a.pipe('purchases/'+str(purchase)+'/approval');check('Approver can read actual contract-priced business form',detail['approvalStatus']==1 and len(detail['items'])==1 and float(detail['items'][0]['productPrice'])==5)
tasks=a.call('/bpm/task/todo-page?pageNo=1&pageSize=100&processDefinitionKey=pipe_purchase_approval')['list'];task=next(t for t in tasks if t.get('processInstanceId')==instance or t.get('processInstance',{}).get('id')==instance)
a.call('/bpm/task/approve',{'id':task['id'],'reason':'合同价格与数量已核对，同意采购','variables':{},'nextAssignees':{}},method='PUT')
for _ in range(20):
 current=next(r for r in a.pipe('purchases') if r['id']==purchase)
 if current['status']==20:break
 time.sleep(.3)
check('Approval writes back native ERP purchase status',current['status']==20 and current['approvalStatus']==2)
check('Applicant gets purchase result notice',any(r['resourceType']=='purchase' and r['resourceId']==str(purchase) for r in a.pipe('notices')))
check('Completed purchase cannot create a second approval',a.pipe('purchases/'+str(purchase)+'/submit',{},raw=True)['code']!=0)
check('Non-purchase worker cannot inspect purchase prices',w.pipe('purchases/'+str(purchase)+'/approval',raw=True)['code']==403)
info=a.call('/system/auth/get-permission-info');flat=[]
def collect(nodes):
 for n in nodes:flat.append(n);collect(n.get('children')or[])
collect(info['menus']);ids={n['id'] for n in flat}
check('Customer menu omits unrelated HR, finance and office pages',not ids.intersection({1486,1585,1571,679,8340,8370,8450,12913,1185,1091,1162}))
check('Customer menu omits unrelated CRM and MES operating siblings',not ids.intersection({735,487,493,580,481,505,511,566,594,960,1185,1091,1162,1012,1078}))
check('Customer menu keeps employee, equipment, approval and documents',{1478,1540,1040,156,166,8390,972001}.issubset(ids))
settings=a.pipe('settings');check('WeCom configured state does not expose secret','secret' not in settings['config'])
status=a.pipe('quality-scan/status');check('OCR model and layout services are ready',status['available'] and status['regionAvailable'])
result={'version':c.state['version'],'checkedAt':time.time(),'checks':checks,'count':len(checks),'purchaseId':purchase,'processInstanceId':instance,'courseId':course_id,'boundaries':{'wecom':'客户凭据待联调','kingdee':'Excel交付，非真实金蝶导入验收','guanjia':'Excel交换与回执，非真实外部系统'}}
(c.ROOT/'.runtime/pipe-erp/customer-verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),'utf8')
print('Completed '+str(len(checks))+' customer checks.')
