"""Replay core business using existing QA roles; never enables identity administration."""
from pathlib import Path
from datetime import date, timedelta, datetime, timezone
from decimal import Decimal
import importlib.util, json, uuid, concurrent.futures

spec=importlib.util.spec_from_file_location('client',Path(__file__).with_name('pipe-customer-client.py'))
c=importlib.util.module_from_spec(spec);spec.loader.exec_module(c)
qa=json.loads((c.ROOT/'.runtime/pipe-erp/qa-accounts.json').read_text('utf8'))
assert qa['purpose']=='pipe-erp-qa'
a=c.admin();w=c.Api(qa['worker']);other=c.Api(qa['outsider']);checks=[]
key=lambda:uuid.uuid4().hex
def check(name,ok=True):
    assert ok,name
    checks.append(name);print('PASS '+name,flush=True)

template=next(row for row in a.pipe('plans') if row['id']==qa['planId'])
previous=date.today().replace(day=1)-timedelta(days=1)
while c.sql("SELECT (SELECT COUNT(*) FROM work_pipe_payrun WHERE tenant_id="+str(c.state['tenantId'])+" AND period="+c.manager.quoted(str(previous)[:7])+")+(SELECT COUNT(*) FROM work_pipe_report WHERE tenant_id="+str(c.state['tenantId'])+" AND DATE_FORMAT(report_date,'%Y-%m')="+c.manager.quoted(str(previous)[:7])+" AND status IN ('SUBMITTED','INSPECTED'))")!='0':
    previous=previous.replace(day=1)-timedelta(days=1)
assert previous.year>=2025
day=previous.replace(day=15).isoformat();product=qa['products']['pipe']
plan_day=lambda value:datetime.fromtimestamp(value/1000,timezone(timedelta(hours=8))).date().isoformat() if isinstance(value,(int,float)) else value[:10]
occupied={plan_day(row['startsAt']) for row in a.pipe('plans') if row['machineryId']==template['machineryId'] and row['status']!='CANCELLED'}
while day in occupied:
    day=(date.fromisoformat(day)+timedelta(days=1)).isoformat()
assert day[:7]==str(previous)[:7]
boot=a.pipe('bootstrap');customer=boot['customers'][0]['id'];supplier=boot['suppliers'][0]['id']
order_body={'customerId':customer,'items':[{'productId':product,'quantity':100,'unitPrice':30,'taxPercent':13}],'requestKey':key(),'remark':'兼容修复回归'}
order=a.pipe('orders',order_body)
check('Order retry does not duplicate the order',a.pipe('orders',order_body)==order)
a.pipe('orders/'+str(order)+'/approve',{})
line=next(row for row in a.pipe('orders') if row['orderId']==order)
body={'orderItemId':line['id'],'teamId':qa['teamId'],'machineryId':template['machineryId'],'quantity':50,'startsAt':day+' 08:00:00','endsAt':day+' 20:00:00','requestKey':key()}
plan=a.pipe('plans',body)
check('Production permits partial scheduling',bool(plan))
check('Overlapping device plan is rejected',a.pipe('plans',{**body,'requestKey':key()},raw=True)['code']!=0)
check('Assigned worker sees the task and unrelated worker cannot',any(row['id']==plan for row in w.pipe('plans')) and not any(row['id']==plan for row in other.pipe('plans')))
report_body={'planId':plan,'reportDate':day,'quantity':50,'materials':[{'productId':qa['products']['raw'],'supplierId':supplier,'supplierBatch':'REG-'+key()[:8],'quantity':40}],'requestKey':key()}
report=w.pipe('reports',report_body)
check('Reporting retry does not duplicate production',w.pipe('reports',report_body)==report)
check('Same key cannot alter reported quantity',w.pipe('reports',{**report_body,'quantity':49},raw=True)['code']!=0)
check('Worker cannot approve own reported output',w.pipe('reports/'+report+'/accept',{'revision':1},raw=True)['code']==403)
check('Other worker cannot read the production batch',other.pipe('reports/'+report,raw=True)['code'] in (403,404))
check('Inspection sample cannot replace batch totals',a.pipe('reports/'+report+'/inspect',{'revision':1,'sampleQty':10,'sampleDefectQty':2,'qualifiedQty':8,'rejectedQty':2,'result':'FAIL','defectNote':'壁厚偏差','disposition':'隔离复检'},raw=True)['code']==400)
a.pipe('reports/'+report+'/inspect',{'revision':1,'sampleQty':10,'sampleDefectQty':2,'qualifiedQty':40,'rejectedQty':10,'result':'FAIL','defectNote':'兼容回归·壁厚偏差','disposition':'隔离复检'})
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
    list(pool.map(lambda _:a.pipe('reports/'+report+'/accept',{'revision':2}),range(2)))
entries=[row for row in a.pipe('exchanges') if row['sourceId']==report and row['sourceType']=='PRODUCTION']
check('Concurrent warehouse approval creates one stock event',len(entries)==1 and Decimal(str(entries[0]['quantity']))==40)
check('Batch records qualified and rejected quantities',a.pipe('reports/'+report)['status']=='ACCEPTED' and a.pipe('reports/'+report)['rejectedQty']==10)
check('Worker payload omits team payroll amount','pieceAmount' not in w.pipe('reports/'+report))
dispatch={'reportId':report,'quantity':10,'dispatchedAt':date.today().isoformat()+' 10:00:00','requestKey':key()}
check('Missing external inventory confirmation prevents delivery',a.pipe('dispatches',dispatch,raw=True)['code']!=0)
entry=entries[0];receipt={'id':entry['id'],'externalCode':entry['externalCode'],'quantity':40,'externalNo':'GJP-REG-'+key()[:8]}
check('Receipt must match stock quantity',a.pipe('exchanges/acknowledge',{'items':[{**receipt,'quantity':41}]},raw=True)['code']==400)
a.pipe('exchanges/acknowledge',{'items':[receipt]});a.pipe('exchanges/acknowledge',{'items':[receipt]})
a.pipe('dispatches',dispatch)
check('Excess delivery is rejected',a.pipe('dispatches',{**dispatch,'quantity':31,'requestKey':key()},raw=True)['code']!=0)
progress=next(row for row in a.pipe('orders') if row['id']==line['id'])
check('Order reflects produced quantity and customer pickup',Decimal(str(progress['producedQty']))==50 and Decimal(str(progress['deliveredQty']))==10 and Decimal(str(progress['remainingQty']))==90)
daily=a.pipe('daily?from='+day+'&to='+day)
check('Daily output aggregates approved production',any(row['productId']==product and Decimal(str(row['qualifiedQty']))==40 for row in daily))
run=a.pipe('payruns',{'period':day[:7]})
pay=next(row for row in a.pipe('payruns/'+run+'/lines') if row['employeeId']==qa['worker']['employeeId'])
expected=Decimal(str(a.pipe('reports/'+report)['pieceAmount']))
check('Payroll uses snapshotted piece wages',Decimal(str(pay['piecePay']))==expected and expected>0)
a.pipe('payruns/'+run+'/confirm',{'revision':1})
check('Confirmed payroll cannot be edited',a.pipe('payruns/'+run+'/adjust',{'revision':2,'employeeId':qa['worker']['employeeId'],'adjustment':'1.00','reason':'回归'},raw=True)['code']!=0)
check('Payslip belongs only to its employee',len(w.pipe('payruns/'+run+'/lines'))==1 and other.pipe('payruns/'+run+'/lines')==[])
result={'version':c.state['version'],'count':len(checks),'checks':checks,'reportId':report,'payrunId':run}
(c.ROOT/'.runtime/pipe-erp/customer/runtime-business-verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),'utf8')
print('Completed '+str(len(checks))+' core business checks; existing QA identity files unchanged.',flush=True)
