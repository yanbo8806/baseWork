"""Create a readable synthetic client demonstration in QA8190; retains prior records."""
import importlib.util,json,secrets,sys,hashlib
from pathlib import Path
from datetime import date,timedelta
sys.stdout.reconfigure(encoding='utf8')
spec=importlib.util.spec_from_file_location('demo',Path(__file__).with_name('pipe-demo-client.py'));m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
a=m.admin;q=m.q;sql=m.sql;key=m.key;today=date.today();out=m.FOLDER/'video';out.mkdir(exist_ok=True)
manifest=out/'scenario.json'
if manifest.exists():print('Existing owned video scenario retained.');raise SystemExit(0)
checkpoint=out/'seed-checkpoint.json';cache=json.loads(checkpoint.read_text('utf8')) if checkpoint.exists() else {}
def remembered(name,fn):
 if name not in cache:cache[name]=fn();checkpoint.write_text(json.dumps(cache,ensure_ascii=False,indent=2),'utf8')
 return cache[name]
original=m.Api.call
def cached_call(self,path,data=None,method=None):
 if data is None or path=='/system/auth/login':return original(self,path,data,method)
 clean={k:v for k,v in data.items() if k!='requestKey'}
 stamp=hashlib.sha256(json.dumps([getattr(self,'user',0),path,clean,method],sort_keys=True,ensure_ascii=False).encode()).hexdigest()
 return remembered(stamp,lambda:original(self,path,data,method))
m.Api.call=cached_call
def insert(table,**values):
 assert table in {'erp_product_unit','erp_product_category','erp_product','erp_customer','erp_supplier','hrm_employee','hrm_salary_employee_info','hrm_attendance_group'}
 values['tenant_id']=m.state['tenantId'];encode=lambda v:'NULL' if v is None else str(v) if isinstance(v,(int,float)) else q(v)
 stamp='insert:'+table+json.dumps(values,sort_keys=True,ensure_ascii=False)
 def create():
  if 'name' in values:
   old=sql('SELECT id FROM '+table+' WHERE tenant_id=10001 AND name='+q(values['name'])+' LIMIT 1')
   if old:return int(old)
  return int(sql('INSERT INTO '+table+'('+','.join(values)+') VALUES('+','.join(encode(v) for v in values.values())+');SELECT LAST_INSERT_ID();').splitlines()[-1])
 return remembered(stamp,create)
unit=insert('erp_product_unit',name='根');category=insert('erp_product_category',name='客户演示管材与配件',parent_id=0)
products={}
for code,name,mode in [('pipe','演示·PE给水管 DN110','SELF'),('buy','演示·配套法兰 DN110','BUY'),('raw','演示·PE100树脂原料','MATERIAL'),('spare','演示·挤出机轴承6205','SPARE')]:
 product=insert('erp_product',name=name,unit_id=unit,category_id=category,status=0,bar_code='VIDEO-'+code);products[code]=product
 if sql('SELECT COUNT(*) FROM work_pipe_product WHERE tenant_id=10001 AND product_id='+str(product))=='0':a.pipe('products',{'productId':product,'supplyMode':mode,'externalCode':'DEMO-'+code.upper(),'specification':'DN110 / PN1.0 / 6米' if code=='pipe' else '合成演示物料'})
customer=insert('erp_customer',name='演示·华东市政工程',status=0);supplier=insert('erp_supplier',name='演示·华东材料供应商',status=0)
account=remembered('account',lambda:{'username':'pipevideo'+key()[:5],'password':secrets.token_urlsafe(9)})
user=a.call('/system/user/create',{**account,'nickname':'演示·张师傅','status':0,'postIds':[]});role=a.call('/system/role/create',{'name':'车间员工（客户演示）','code':'video_worker_'+account['username'],'sort':20,'status':0})
a.call('/system/permission/assign-role-menu',{'roleId':role,'menuIds':[972000,972001,972005,972015,972020]});a.call('/system/permission/assign-user-role',{'userId':user,'roleIds':[role]})
employee=insert('hrm_employee',name='演示·张师傅',job_number='DEMO-01',user_id=user,status=1,entry_status=1,entry_time='2025-01-01 00:00:00',dept_id=0,post_name='挤出操作工',remark='虚构人员，仅用于客户演示')
for idx,name,post in [(2,'李班长','生产班长'),(3,'王质检','质量检验员')]:insert('hrm_employee',name='演示·'+name,job_number='DEMO-0'+str(idx),status=1,entry_status=1,entry_time='2025-01-01 00:00:00',dept_id=0,post_name=post,remark='虚构人员，仅用于客户演示')
insert('hrm_salary_employee_info',employee_id=employee,regular_salary=3800,effect_time='2025-01-01 00:00:00')
worker=m.Api(account);team=a.pipe('teams',{'name':'演示·挤出一班','leaderUserId':a.user});a.pipe('members',{'teamId':team,'employeeId':employee,'validFrom':'2025-01-01','validTo':'2099-12-31','weight':1})
a.pipe('rates',{'teamId':team,'productId':products['pipe'],'validFrom':'2025-01-01','validTo':'2099-12-31','basis':'QUALIFIED','unitPrice':'0.125'})
machine=int(sql("SELECT id FROM mes_dv_machinery WHERE tenant_id=10001 AND code='PIPE-DEMO-01'"))
order=a.pipe('orders',{'customerId':customer,'remark':'客户需求演示：按原料价格灵活分批排产','items':[{'productId':products['pipe'],'quantity':1000,'unitPrice':30,'taxPercent':13},{'productId':products['buy'],'quantity':100,'unitPrice':8,'taxPercent':13}],'requestKey':key()});a.pipe('orders/'+str(order)+'/approve',{})
lines=[r for r in a.pipe('orders') if r['orderId']==order];line=next(r['id'] for r in lines if r['supplyMode']=='SELF');buyline=next(r['id'] for r in lines if r['supplyMode']=='BUY')
def production(day,quantity,good,bad,batch,start='08:00',end='12:00',orderline=line):
 plan=a.pipe('plans',{'orderItemId':orderline,'teamId':team,'machineryId':machine,'quantity':quantity,'startsAt':str(day)+' '+start+':00','endsAt':str(day)+' '+end+':00','requestKey':key()})
 report=worker.pipe('reports',{'planId':plan,'reportDate':str(day),'quantity':quantity,'batchNo':batch,'materials':[{'productId':products['raw'],'supplierId':supplier,'supplierBatch':'YL-DEMO-1120','quantity':quantity*0.8}],'requestKey':key()})
 a.pipe('reports/'+report+'/inspect',{'revision':1,'sampleQty':10,'sampleDefectQty':2 if bad else 0,'qualifiedQty':good,'rejectedQty':bad,'result':'FAIL' if bad else 'PASS','defectNote':'演示：壁厚偏差' if bad else '', 'disposition':'隔离待复检' if bad else ''});a.pipe('reports/'+report+'/accept',{'revision':2})
 return plan,report
plan,report=production(today,500,400,100,'DEMO-'+today.strftime('%Y%m%d')+'-01')
exchange=next(e for e in a.pipe('exchanges') if e['sourceId']==report)
a.pipe('exchanges/acknowledge',{'items':[{'id':exchange['id'],'externalCode':exchange['externalCode'],'quantity':400,'externalNo':'DEMO-模拟入库回执-001'}]})
a.pipe('dispatches',{'reportId':report,'quantity':200,'dispatchedAt':str(today)+' 15:00:00','remark':'演示客户分批提货','requestKey':key()})
liveplan=a.pipe('plans',{'orderItemId':line,'teamId':team,'machineryId':machine,'quantity':300,'startsAt':str(today)+' 16:00:00','endsAt':str(today)+' 23:00:00','requestKey':key()})
previous=today.replace(day=1)-timedelta(days=1)
while sql('SELECT COUNT(*) FROM work_pipe_payrun WHERE tenant_id=10001 AND period='+q(str(previous)[:7]))!='0':previous=previous.replace(day=1)-timedelta(days=1)
oldorder=a.pipe('orders',{'customerId':customer,'remark':'演示历史月份计薪','items':[{'productId':products['pipe'],'quantity':1000,'unitPrice':30,'taxPercent':13}],'requestKey':key()});a.pipe('orders/'+str(oldorder)+'/approve',{});oldline=next(r['id'] for r in a.pipe('orders') if r['orderId']==oldorder)
oldplan,oldreport=production(previous.replace(day=15),1000,800,200,'DEMO-PAY-'+previous.strftime('%Y%m'),orderline=oldline)
payrun=a.pipe('payruns',{'period':str(previous)[:7]});a.pipe('payruns/'+payrun+'/confirm',{'revision':1})
course=a.pipe('courses',{'title':'演示·安全上岗与管材质量培训','version':'2026.11','content':'进入车间佩戴劳动防护用品。检修前停机、断电、挂牌。壁厚异常先隔离本批次，再通知质检复核。按当日生产任务填报总量，合格与不合格由质检和库管核对。','passScore':80,'questions':[{'id':'safe1','prompt':'设备检修前应该先做什么？','options':['停机断电挂牌，确认无残余能量','边生产边检修'],'correct':0},{'id':'safe2','prompt':'发现管材壁厚异常应该怎么办？','options':['隔离本批次并通知质检','直接混入合格品入库'],'correct':0}]})
a.upload('/work/pipe/attachments','安全培训资料：停机断电挂牌；异常批次隔离；报产按实际数量。'.encode('utf8'),'安全培训资料.txt','?type=course&id='+course);a.pipe('courses/'+course+'/publish',{});a.pipe('courses/'+course+'/assign',{'employeeIds':[employee],'dueDate':str(today)})
shift={'weeks':[1,2,3,4,5,6,7],'startTime':'08:00','endTime':'22:00','clockInStartTime':'00:00','clockInEndTime':'23:59','clockOutStartTime':'00:00','clockOutEndTime':'23:59','restStartTime':'12:00','restEndTime':'13:00','excludeRestTime':False}
insert('hrm_attendance_group',name='演示·车间固定白班',employee_ids=str(employee),dept_ids='',open_point_card=1,open_wifi_card=0,shifts=json.dumps([shift]),rest=0,special_dates='[]',points=json.dumps([{'name':'演示厂区','address':'合成定位点','latitude':31.2304,'longitude':121.4737,'radius':500}]),wifis='[]',deduct_rule='{}',default_status=0)
leave=worker.pipe('leaves',{'type':'调休','startTime':str(today+timedelta(days=2))+' 08:00:00','endTime':str(today+timedelta(days=2))+' 17:00:00','day':'1.00','reason':'演示：周末加班后申请调休'})
contract=a.pipe('contracts',{'supplierId':supplier,'contractNo':'演示-采购框架合同-2026','validFrom':'2026-01-01','validTo':'2027-12-31','terms':'合同锁定型号价格，收货核对质量与数量。业务付款登记须附实际凭证。','items':[{'productId':products['buy'],'unitPrice':5,'taxPercent':13},{'productId':products['raw'],'unitPrice':8,'taxPercent':13}]});a.pipe('contracts/'+contract+'/approve',{})
purchase=a.pipe('purchases',{'contractId':contract,'freight':100,'remark':'演示：法兰外购与原料采购','items':[{'productId':products['buy'],'quantity':100,'saleItemId':buyline},{'productId':products['raw'],'quantity':500}],'requestKey':key()});a.pipe('purchases/'+str(purchase)+'/approve',{})
pls=[r for r in a.pipe('purchase-lines') if r['orderId']==purchase]
for row in pls:
 batch='DEMO-'+('FL' if row['productId']==products['buy'] else 'YL')+'-1120';qty=100 if row['productId']==products['buy'] else 500
 common={'purchaseOrderId':purchase,'purchaseItemId':row['id'],'eventDate':str(today),'referenceNo':'DEMO-供应商发运单','supplierBatch':batch}
 a.pipe('supply-events',{**common,'eventType':'SHIP','quantity':qty,'requestKey':key()});a.pipe('incoming-inspections',{'purchaseItemId':row['id'],'supplierBatch':batch,'sampleQty':5,'sampleDefectQty':0,'result':'PASS'});a.pipe('supply-events',{**common,'eventType':'RECEIVE','quantity':int(qty*.6),'requestKey':key()})
for event,amount in [('PAYMENT',2500),('INVOICE',1800)]:a.pipe('supply-events',{'purchaseOrderId':purchase,'eventType':event,'amount':amount,'eventDate':str(today),'referenceNo':'DEMO-'+event,'requestKey':key()})
task=a.pipe('equipment-tasks',{'machineryId':machine,'taskType':'INSPECT','title':'演示·一号线每日巡检','assignedUserId':a.user,'dueAt':str(today)+' 22:00:00','repeatDays':1})
a.pipe('equipment-readings',{'machineryId':machine,'readingDate':str(today),'energyKwh':128.5,'runningHours':8,'remark':'演示人工抄表；产量和原料消耗在关联生产批次中查看'})
a.pipe('spares',{'productId':products['spare'],'minimumQty':5});a.pipe('spare-movements',{'productId':products['spare'],'direction':'IN','quantity':2,'reason':'演示期初备件','externalNo':'DEMO-SP-001','requestKey':key(),'revision':1})
crm=a.call('/crm/customer/create',{'name':'演示·华东市政工程（销售跟进）','ownerUserId':a.user,'level':2,'source':1,'industryId':1,'areaId':310000,'remark':'合成客户，用于业务演示'})
capture=a.pipe('advanced/captures',{'sourceType':'WECHAT_PASTE','transcript':'今天拜访演示·华东市政工程（销售跟进）。客户需要DN110管材，明天发送报价和样品参数。'})['draft']
a.pipe('advanced/captures/'+capture['id']+'/confirm',{'revision':1,'customerId':crm,'summary':capture['summary'],'nextAction':'报价与样品参数确认','nextTime':str(today+timedelta(days=1))+' 09:00:00'})
folders=[]
for name in ['演示·市政管网项目资料','演示·采购合同与验收附件','演示·人员培训档案']:folders.append(a.call('/oa/file-node/create',{'parentId':0,'type':0,'name':name}))
a.pipe('advanced/capacities',{'machineryId':machine,'productId':products['pipe'],'unitsPerHour':100,'setupMinutes':30,'shiftStart':'08:00','shiftEnd':'20:00'})
schedule=a.pipe('advanced/schedules',{'teamId':team,'startsAt':str(today+timedelta(days=1))+'T08:00:00','horizonDays':3,'items':[{'orderItemId':line,'quantity':100,'dueDate':str(today+timedelta(days=1))}]})
gateway=a.pipe('advanced/gateways',{'name':'演示·一号挤出线采集','machineryId':machine,'mode':'SIMULATED','temperatureLimit':220,'responsibleUserId':a.user})
a.pipe('advanced/gateways/'+gateway['id']+'/simulate',{'eventKey':key(),'observedAt':str(today)+'T12:00:00','outputCounter':500,'energyCounter':128.5,'temperature':185,'state':'RUNNING'})
labels=a.pipe('advanced/labels',{'reportId':report,'count':2,'quantityPerLabel':20,'demo':True,'publicNote':'客户需求演示标签，合成业务数据','requestKey':key()})
result={'purpose':'pipe-video-qa','version':m.state['version'],'worker':{**account,'userId':user,'employeeId':employee},'products':products,'teamId':team,'machineId':machine,'orderId':order,'orderNo':lines[0]['orderNo'],'planId':liveplan,'reportId':report,'courseId':course,'payrunId':payrun,'period':str(previous)[:7],'contractId':contract,'purchaseId':purchase,'taskId':task,'crmCustomerId':crm,'crmName':'演示·华东市政工程（销售跟进）','scheduleId':schedule,'gatewayId':gateway['id'],'label':labels[0],'folderId':folders[0],'leaveId':leave,'supplierId':supplier}
manifest.write_text(json.dumps(result,ensure_ascii=False,indent=2),'utf8');print('Created readable synthetic video scenario; credentials only in private runtime manifest.')
