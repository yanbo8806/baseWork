"""Exercise real pipe workflows only in the dedicated local QA installation. Never targets a client DB."""
from pathlib import Path
import concurrent.futures
import importlib.util
import json
import secrets
import uuid
import urllib.request
import urllib.error
from datetime import date, timedelta
from decimal import Decimal

ROOT=Path(__file__).resolve().parents[1]
FOLDER=ROOT/'.runtime/pipe-erp/instance'
spec=importlib.util.spec_from_file_location('pipe_manage',ROOT/'scripts/manage-standalone.py')
manage=importlib.util.module_from_spec(spec);spec.loader.exec_module(manage)
folder,state=manage.load_install(FOLDER)
assert folder == FOLDER.resolve() and state['company']=='管材ERP验收企业' and state['port']==8190
release=Path(state['release']);cmd=manage.command(folder,state,release)
assert 'pipe' in state['modules']
sql=lambda text:manage.sql(cmd,text)
q=manage.quoted
def insert(table,**values):
    allowed={'erp_product_unit','erp_product_category','erp_product','erp_customer','erp_supplier','hrm_employee','mes_dv_machinery','hrm_attendance_group','hrm_salary_employee_info'}
    assert table in allowed
    values['tenant_id']=state['tenantId']
    encoded=lambda v:'NULL' if v is None else str(v) if isinstance(v,(int,float)) else q(v)
    return int(sql('INSERT INTO '+table+'('+','.join(values)+') VALUES('+','.join(encoded(v) for v in values.values())+');SELECT LAST_INSERT_ID();').splitlines()[-1])
BASE='http://127.0.0.1:8190/admin-api'
checks=[]
def check(name,ok=True):
    assert ok,name
    checks.append(name);print('PASS '+name,flush=True)
class Api:
    def __init__(self,account=None):
        self.headers={'Content-Type':'application/json','tenant-id':str(state['tenantId'])}
        if account:
            login=self('/system/auth/login',{k:account[k] for k in ('username','password')})
            self.headers['Authorization']='Bearer '+login['accessToken'];self.user=login['userId']
    def __call__(self,path,data=None,raw=False,method=None):
        req=urllib.request.Request(BASE+path,data=None if data is None else json.dumps(data,ensure_ascii=False).encode(),headers=self.headers,method=method)
        try: response=urllib.request.urlopen(req,timeout=90)
        except urllib.error.HTTPError as e:response=e
        result=json.load(response)
        if raw:return result
        if result.get('code')!=0:raise RuntimeError(path+': '+str(result.get('code'))+' '+str(result.get('msg')))
        return result['data']
    def pipe(self,path,data=None,**kw):return self('/work/pipe/'+path,data,**kw)
    def download(self,path):return urllib.request.urlopen(urllib.request.Request(BASE+'/work/pipe/'+path,headers=self.headers),timeout=90).read()
admin=Api(json.loads((FOLDER/'bootstrap-admin.json').read_text('utf8')))
key=lambda:uuid.uuid4().hex
suffix=key()[:7]
today=date.today();previous=today.replace(day=1)-timedelta(days=1)
while int(sql('SELECT COUNT(*) FROM work_pipe_payrun WHERE tenant_id='+str(state['tenantId'])+' AND period='+q(str(previous)[:7])))>0:
    previous=previous.replace(day=1)-timedelta(days=1)
report_day=previous.replace(day=min(previous.day,15))
start=str(report_day)+' 08:00:00';end=str(report_day)+' 20:00:00'
boot=admin.pipe('bootstrap');check('Module authorization and clean bootstrap', 'settings' in boot['permissions'])
unit=insert('erp_product_unit',name='根')
category=insert('erp_product_category',name='验收管材'+suffix,parent_id=0)
products={name:insert('erp_product',name='验收'+label+suffix,unit_id=unit,category_id=category,status=0,bar_code=name+suffix) for name,label in [('pipe','PE管DN110'),('buy','法兰'),('raw','树脂'),('spare','轴承')]}
customer=insert('erp_customer',name='验收工程客户'+suffix,status=0)
supplier=insert('erp_supplier',name='验收供应商'+suffix,status=0)
machine=insert('mes_dv_machinery',name='验收挤出机'+suffix,code='QA-'+suffix,status=1)
for name,mode in [('pipe','SELF'),('buy','BUY'),('raw','MATERIAL'),('spare','SPARE')]:admin.pipe('products',{'productId':products[name],'supplyMode':mode,'externalCode':'QA-'+name+'-'+suffix})
accounts=[];employees=[]
for index in range(2):
    account={'username':'pipe'+suffix+str(index),'password':secrets.token_urlsafe(9)}
    user=admin('/system/user/create',{**account,'nickname':'验收员工'+str(index),'status':0,'postIds':[]})
    role=admin('/system/role/create',{'name':'管材验收工人'+suffix+str(index),'code':'pipe_worker_'+suffix+str(index),'sort':10,'status':0})
    admin('/system/permission/assign-role-menu',{'roleId':role,'menuIds':[972000,972001,972005,972015]})
    admin('/system/permission/assign-user-role',{'userId':user,'roleIds':[role]})
    employee=insert('hrm_employee',name='验收工人'+str(index)+suffix,job_number='P'+suffix+str(index),user_id=user,status=1,entry_status=1,entry_time='2025-01-01 00:00:00',dept_id=0)
    accounts.append({**account,'userId':user,'roleId':role,'employeeId':employee});employees.append(employee)
worker=Api(accounts[0]);outsider=Api(accounts[1])
team=admin.pipe('teams',{'name':'生产一班'+suffix,'leaderUserId':admin.user})
for index,employee in enumerate(employees[:1]):admin.pipe('members',{'teamId':team,'employeeId':employee,'validFrom':'2025-01-01','validTo':'2099-12-31','weight':1})
admin.pipe('rates',{'teamId':team,'productId':products['pipe'],'validFrom':'2025-01-01','validTo':'2099-12-31','basis':'QUALIFIED','unitPrice':'0.125'})
check('Duplicate effective piece rate rejected',admin.pipe('rates',{'teamId':team,'productId':products['pipe'],'validFrom':'2026-01-01','validTo':'2026-12-31','basis':'TOTAL','unitPrice':1},raw=True)['code']!=0)
order_body={'customerId':customer,'items':[{'productId':products['pipe'],'quantity':100,'unitPrice':30,'taxPercent':13},{'productId':products['buy'],'quantity':10,'unitPrice':8,'taxPercent':13}],'requestKey':key()}
order=admin.pipe('orders',order_body);check('Native ERP order uses idempotent request',admin.pipe('orders',order_body)==order)
admin.pipe('orders/'+str(order)+'/approve',{})
order_lines=[r for r in admin.pipe('orders') if r['orderId']==order]
line=next(r['id'] for r in order_lines if r['productId']==products['pipe']);buyline=next(r['id'] for r in order_lines if r['productId']==products['buy'])
plan_body={'orderItemId':line,'teamId':team,'machineryId':machine,'quantity':50,'startsAt':start,'endsAt':end,'requestKey':key()}
plan=admin.pipe('plans',plan_body);check('Partial production plan is permitted',plan is not None)
check('Equipment scheduling collision rejected',admin.pipe('plans',{**plan_body,'requestKey':key()},raw=True)['code']!=0)
check('Worker sees own team plan only',any(p['id']==plan for p in worker.pipe('plans')) and not any(p['id']==plan for p in outsider.pipe('plans')))
report_body={'planId':plan,'reportDate':str(report_day),'quantity':50,'materials':[{'productId':products['raw'],'supplierId':supplier,'supplierBatch':'RAW-'+suffix,'quantity':40}],'requestKey':key()}
report=worker.pipe('reports',report_body);check('Double report submit does not duplicate',worker.pipe('reports',report_body)==report)
check('Changed body with old idempotency key rejected',worker.pipe('reports',{**report_body,'quantity':49},raw=True)['code']!=0)
check('Unrelated employee cannot read report',outsider.pipe('reports/'+report,raw=True)['code'] in (403,404))
check('Worker cannot approve own report',worker.pipe('reports/'+report+'/accept',{'revision':1},raw=True)['code']==403)
check('Sample counts cannot replace batch totals',admin.pipe('reports/'+report+'/inspect',{'revision':1,'sampleQty':10,'sampleDefectQty':2,'qualifiedQty':8,'rejectedQty':2,'result':'FAIL','defectNote':'壁厚偏差','disposition':'隔离'},raw=True)['code']==400)
admin.pipe('reports/'+report+'/inspect',{'revision':1,'sampleQty':10,'sampleDefectQty':2,'qualifiedQty':40,'rejectedQty':10,'result':'FAIL','defectNote':'壁厚偏差','disposition':'隔离返工'})
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:list(pool.map(lambda _:admin.pipe('reports/'+report+'/accept',{'revision':2}),range(2)))
entries=[e for e in admin.pipe('exchanges') if e['sourceId']==report and e['sourceType']=='PRODUCTION']
check('Concurrent warehouse approval creates one stock event',len(entries)==1 and Decimal(str(entries[0]['quantity']))==40)
check('Piece wages are snapshot and cent-exact',Decimal(str(admin.pipe('reports/'+report)['pieceAmount']))==Decimal('5.00'))
check('Worker does not receive team payroll amounts','pieceAmount' not in worker.pipe('reports/'+report))
dispatch={'reportId':report,'quantity':10,'dispatchedAt':str(today)+' 09:00:00','requestKey':key()}
check('Unconfirmed external stock blocks dispatch',admin.pipe('dispatches',dispatch,raw=True)['code']!=0)
entry=entries[0];receipt={'id':entry['id'],'externalCode':entry['externalCode'],'quantity':40,'externalNo':'GJP-IN-'+suffix}
check('Wrong receipt quantity rejected',admin.pipe('exchanges/acknowledge',{'items':[{**receipt,'quantity':41}]},raw=True)['code']==400)
admin.pipe('exchanges/acknowledge',{'items':[receipt]});admin.pipe('exchanges/acknowledge',{'items':[receipt]})
admin.pipe('dispatches',dispatch);check('Excess dispatch rejected',admin.pipe('dispatches',{**dispatch,'quantity':31,'requestKey':key()},raw=True)['code']!=0)
progress=next(o for o in admin.pipe('orders') if o['id']==line);check('Sales line reflects partial production and delivery',Decimal(str(progress['producedQty']))==50 and Decimal(str(progress['deliveredQty']))==10 and Decimal(str(progress['remainingQty']))==90)
daily=admin.pipe('daily?from='+str(report_day)+'&to='+str(report_day));check('Daily report comes from accepted records',any(Decimal(str(d['qualifiedQty']))==40 and d['productId']==products['pipe'] for d in daily))
period=str(previous)[:7]
run=admin.pipe('payruns',{'period':period});pay=next(r for r in admin.pipe('payruns/'+run+'/lines') if r['employeeId']==employees[0]);check('Payroll includes production piece wages',Decimal(str(pay['piecePay']))==Decimal('5.00'))
admin.pipe('payruns/'+run+'/confirm',{'revision':1});check('Confirmed payroll is locked',admin.pipe('payruns/'+run+'/adjust',{'revision':2,'employeeId':employees[0],'adjustment':'1.00','reason':'test'},raw=True)['code']!=0)
check('Payslip is scoped to employee',len(worker.pipe('payruns/'+run+'/lines'))==1 and outsider.pipe('payruns/'+run+'/lines')==[])
course=admin.pipe('courses',{'title':'设备安全培训'+suffix,'version':'1.0','content':'检修前必须断电，确认无残余能量后再操作。','passScore':80,'questions':[{'id':'q1','prompt':'检修前应当如何操作？','options':['断电并确认','直接检修'],'correct':0}]})
admin.pipe('courses/'+course+'/publish',{});admin.pipe('courses/'+course+'/assign',{'employeeIds':[employees[0]],'dueDate':str(today)})
student=worker.pipe('courses/'+course);check('Answer key is never sent to learner','correct' not in student['questions'][0])
check('Unassigned course is private',outsider.pipe('courses/'+course,raw=True)['code'] in (403,404))
check('Exam requires learning confirmation',worker.pipe('courses/'+course+'/exam',{'answers':{'q1':0},'requestKey':key()},raw=True)['code']!=0)
worker.pipe('courses/'+course+'/learn',{'complete':False});worker.pipe('courses/'+course+'/learn',{'complete':True})
attempt=worker.pipe('courses/'+course+'/exam',{'answers':{'q1':1},'requestKey':key()});check('Server grades wrong answer as failed',attempt['score']==0 and not attempt['passed'])
attempt=worker.pipe('courses/'+course+'/exam',{'answers':{'q1':0},'requestKey':key()});check('Retake preserves previous attempt',attempt['score']==100 and len([r for r in admin.pipe('training-records') if r['courseId']==course])==2)
task=admin.pipe('equipment-tasks',{'machineryId':machine,'taskType':'INSPECT','title':'检查轴承'+suffix,'assignedUserId':admin.user,'dueAt':str(today)+' 17:00:00','repeatDays':7})
admin.pipe('equipment-tasks/'+task+'/complete',{'revision':1,'result':'无异常'});check('Recurring maintenance creates next task',len([t for t in admin.pipe('equipment-tasks') if t['title']=='检查轴承'+suffix])==2)
admin.pipe('spares',{'productId':products['spare'],'minimumQty':3})
move={'productId':products['spare'],'direction':'IN','quantity':5,'reason':'备件采购','externalNo':'GJP-SPARE-'+suffix,'requestKey':key(),'revision':1}
movement=admin.pipe('spare-movements',move);check('Spare movement retry is idempotent',admin.pipe('spare-movements',move)==movement)
check('Spare request key cannot overwrite different content',admin.pipe('spare-movements',{**move,'quantity':4},raw=True)['code']!=0)
check('Spare negative inventory rejected',admin.pipe('spare-movements',{**move,'direction':'OUT','quantity':6,'requestKey':key(),'revision':2},raw=True)['code']!=0)
contract=admin.pipe('contracts',{'supplierId':supplier,'contractNo':'HT-'+suffix,'validFrom':str(today.replace(day=1)),'validTo':'2099-12-31','items':[{'productId':products['buy'],'unitPrice':5,'taxPercent':13}]})
admin.pipe('contracts/'+contract+'/approve',{})
purchase=admin.pipe('purchases',{'contractId':contract,'freight':10,'items':[{'productId':products['buy'],'quantity':10,'saleItemId':buyline}],'requestKey':key()})
if not admin.pipe('setup/flows')['pipe_purchase_approval']['configured']:admin.pipe('setup/purchase-flow',{'reviewerUserId':admin.user})
purchase_instance=admin.pipe('purchases/'+str(purchase)+'/submit',{})
purchase_tasks=admin('/bpm/task/todo-page?pageNo=1&pageSize=100&processDefinitionKey=pipe_purchase_approval')['list']
purchase_task=next(t for t in purchase_tasks if t.get('processInstanceId')==purchase_instance or t.get('processInstance',{}).get('id')==purchase_instance)
admin('/bpm/task/approve',{'id':purchase_task['id'],'reason':'验收采购审批通过','variables':{},'nextAssignees':{}},method='PUT')
check('Purchase is approved by a real BPM instance',next(r for r in admin.pipe('purchases') if r['id']==purchase)['status']==20)
pl=next(l for l in admin.pipe('purchase-lines') if l['orderId']==purchase)
event={'purchaseOrderId':purchase,'purchaseItemId':pl['id'],'eventDate':str(today),'referenceNo':'SUP-'+suffix,'supplierBatch':'BUY-'+suffix,'requestKey':key()}
admin.pipe('supply-events',{**event,'eventType':'PAYMENT','amount':20})
admin.pipe('supply-events',{**event,'eventType':'SHIP','quantity':10,'requestKey':key()})
check('Incoming inspection gates receiving',admin.pipe('supply-events',{**event,'eventType':'RECEIVE','quantity':6,'requestKey':key()},raw=True)['code']!=0)
admin.pipe('incoming-inspections',{'purchaseItemId':pl['id'],'supplierBatch':'BUY-'+suffix,'sampleQty':2,'sampleDefectQty':0,'result':'PASS'})
admin.pipe('incoming-inspections',{'purchaseItemId':pl['id'],'supplierBatch':'BUY-'+suffix,'sampleQty':2,'sampleDefectQty':1,'result':'FAIL','defectNote':'复检发现裂纹','disposition':'隔离等待复检'})
check('Latest failed incoming inspection blocks an old pass',admin.pipe('supply-events',{**event,'eventType':'RECEIVE','quantity':6,'requestKey':key()},raw=True)['code']!=0)
admin.pipe('incoming-inspections',{'purchaseItemId':pl['id'],'supplierBatch':'BUY-'+suffix,'sampleQty':2,'sampleDefectQty':0,'result':'PASS'})
check('Incoming QC trace remains queryable',len([r for r in admin.pipe('incoming-inspections') if r['purchaseLineId']==pl['id']])==3)
check('Worker cannot read incoming QC ledger',worker.pipe('incoming-inspections',raw=True)['code']==403)
received=admin.pipe('supply-events',{**event,'eventType':'RECEIVE','quantity':6,'requestKey':key()})
pl=next(l for l in admin.pipe('purchase-lines') if l['orderId']==purchase);check('In-transit and received quantities are independent',Decimal(str(pl['inTransitQty']))==4 and Decimal(str(pl['receivedQty']))==6)
check('Excel exports are actual XLSX',admin.download('export/exchange').startswith(b'PK') and admin.download('export/payroll?id='+run).startswith(b'PK'))
check('Missing WeCom credentials fail explicitly',Api()('/work/pipe-auth/authorize',{'verifier':key()+key()},raw=True)['code']!=0)
check('Worker cannot configure integration or read audit',worker.pipe('settings',raw=True)['code']==403 and worker.pipe('audit',raw=True)['code']==403)
foreign=insert('erp_product',name='not-used',unit_id=unit,category_id=category,status=0)
sql('UPDATE erp_product SET tenant_id=90002 WHERE id='+str(foreign))
check('Forged cross-tenant product reference rejected',admin.pipe('products',{'productId':foreign,'supplyMode':'SELF','externalCode':'FOREIGN'},raw=True)['code'] in (403,404))
manifest={'purpose':'pipe-erp-qa','baseUrl':'http://localhost:8190','tenantId':state['tenantId'],'worker':accounts[0],'outsider':accounts[1],'reportId':report,'planId':plan,'courseId':course,'payrunId':run,'products':products,'teamId':team,'checks':checks}
(ROOT/'.runtime/pipe-erp/qa-accounts.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),'utf8')
(ROOT/'.runtime/pipe-erp/api-verification.json').write_text(json.dumps({'version':state['version'],'checks':checks,'count':len(checks)},ensure_ascii=False,indent=2),'utf8')
print('Completed '+str(len(checks))+' API checks. Credentials retained only in private runtime files.',flush=True)
