"""Extended regression on the dedicated pipe QA instance; no external WeCom messages."""
import json, importlib.util, urllib.request, urllib.error, uuid, io, zipfile
from xml.sax.saxutils import escape
from pathlib import Path
from datetime import datetime,timedelta
ROOT=Path(__file__).resolve().parents[1];FOLDER=ROOT/'.runtime/pipe-erp/instance'
spec=importlib.util.spec_from_file_location('pipe_manage',ROOT/'scripts/manage-standalone.py');manager=importlib.util.module_from_spec(spec);spec.loader.exec_module(manager)
folder,state=manager.load_install(FOLDER);assert state['company']=='管材ERP验收企业' and state['port']==8190
cmd=manager.command(folder,state,Path(state['release']));sql=lambda value:manager.sql(cmd,value);q=manager.quoted
accounts=json.loads((ROOT/'.runtime/pipe-erp/qa-accounts.json').read_text('utf8'));assert accounts['purpose']=='pipe-erp-qa'
BASE='http://127.0.0.1:8190/admin-api';checks=[]
class Api:
 def __init__(self,account):
  self.headers={'tenant-id':str(state['tenantId']),'Content-Type':'application/json'};login=self.call('/system/auth/login',{k:account[k] for k in ('username','password')});self.user=login['userId'];self.headers['Authorization']='Bearer '+login['accessToken']
 def call(self,path,data=None,raw=False,method=None):
  req=urllib.request.Request(BASE+path,data=None if data is None else json.dumps(data,ensure_ascii=False).encode(),headers=self.headers,method=method)
  try:result=json.load(urllib.request.urlopen(req,timeout=90))
  except urllib.error.HTTPError as e:result=json.load(e)
  if raw:return result
  if result.get('code')!=0:raise RuntimeError(path+': '+str(result.get('code'))+' '+str(result.get('msg')))
  return result['data']
 def pipe(self,path,data=None,**kw):return self.call('/work/pipe/'+path,data,**kw)
 def download(self,path):return urllib.request.urlopen(urllib.request.Request(BASE+'/work/pipe/'+path,headers=self.headers),timeout=90).read()
 def upload(self,path,content,name='qa.txt'):
  boundary='pipe'+uuid.uuid4().hex;crlf=bytes([13,10]);part=('--'+boundary).encode()+crlf+('Content-Disposition: form-data; name="file"; filename="'+name+'"').encode()+crlf+b'Content-Type: application/octet-stream'+crlf+crlf+content+crlf+('--'+boundary+'--').encode()+crlf
  headers={**self.headers,'Content-Type':'multipart/form-data; boundary='+boundary};req=urllib.request.Request(BASE+'/work/pipe/'+path,data=part,headers=headers)
  return json.load(urllib.request.urlopen(req,timeout=90))
def check(name,ok=True):assert ok,name;checks.append(name);print('PASS '+name,flush=True)
admin=Api(json.loads((FOLDER/'bootstrap-admin.json').read_text('utf8')));worker=Api(accounts['worker']);outsider=Api(accounts['outsider'])
check('Root menu is an absolute Vue route',sql('SELECT path FROM system_menu WHERE id=972000')=='/pipe')
boot=admin.pipe('bootstrap');customer=boot['customers'][0]['id'];product=accounts['products']['pipe']
order=admin.pipe('orders',{'customerId':customer,'items':[{'productId':product,'quantity':1,'unitPrice':3,'taxPercent':0} for _ in range(120)],'requestKey':uuid.uuid4().hex})
check('One order supports 120 lines',len([r for r in admin.pipe('orders') if r['orderId']==order])==120)
template=admin.download('export/order-template');product_code=next(p['externalCode'] for p in boot['products'] if p['id']==product)
rows=[['管家婆产品编码','数量','单价','税率百分比','备注']]+[[product_code,'1','3','0','批量导入验收'] for _ in range(120)]
sheet='<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetData>'+''.join('<row r="'+str(i+1)+'">'+''.join('<c r="'+chr(65+j)+str(i+1)+'" t="inlineStr"><is><t>'+escape(v)+'</t></is></c>' for j,v in enumerate(row))+'</row>' for i,row in enumerate(rows))+'</sheetData></worksheet>'
output=io.BytesIO()
with zipfile.ZipFile(io.BytesIO(template)) as original,zipfile.ZipFile(output,'w',zipfile.ZIP_DEFLATED) as modified:
 for item in original.infolist():modified.writestr(item,sheet.encode('utf8') if item.filename=='xl/worksheets/sheet1.xml' else original.read(item.filename))
import_path='orders/import?customerId='+str(customer)+'&requestKey='+uuid.uuid4().hex
imported=admin.upload(import_path,output.getvalue(),'order.xlsx');assert imported['code']==0,str(imported)
check('120-line XLSX order import is persisted',len([r for r in admin.pipe('orders') if r['orderId']==imported['data']])==120)
check('XLSX retry preserves one order',admin.upload(import_path,output.getvalue(),'order.xlsx')['data']==imported['data'])
existing=next(r for r in admin.pipe('orders') if r['id']==admin.pipe('reports/'+accounts['reportId'])['orderItemId'])
check('Native ERP cannot unapprove a downstream production order',admin.call('/erp/sale/order/update-status?id='+str(existing['orderId'])+'&status=10',raw=True,method='PUT')['code']!=0)
course=admin.pipe('courses',{'title':'附件隔离'+uuid.uuid4().hex[:6],'version':'1','content':'安全资料','passScore':80,'questions':[{'id':'q','prompt':'检修是否断电','options':['是','否'],'correct':0}]})
uploaded=admin.upload('attachments?type=course&id='+course,b'QA safety record');assert uploaded['code']==0;attachment=uploaded['data']
check('Foreign learner cannot download private draft attachment',outsider.pipe('attachments/'+attachment,raw=True)['code'] in (403,404,409))
admin.pipe('courses/'+course+'/publish',{})
check('Published training attachments are immutable',admin.upload('attachments?type=course&id='+course,b'changed')['code']!=0)
admin.pipe('courses/'+course+'/assign',{'employeeIds':[accounts['worker']['employeeId']],'dueDate':datetime.now().date().isoformat()})
check('Assigned learner sees attachment metadata',len(worker.pipe('attachments?type=course&id='+course))==1)
shift={'weeks':[1,2,3,4,5,6,7],'startTime':'00:01','endTime':'23:59','clockInStartTime':'00:00','clockInEndTime':'23:58','clockOutStartTime':'00:02','clockOutEndTime':'23:59','restStartTime':'12:00','restEndTime':'13:00','excludeRestTime':False}
employee=accounts['worker']['employeeId']
if sql('SELECT COUNT(*) FROM hrm_attendance_group WHERE tenant_id='+str(state['tenantId'])+" AND name='管材QA定位考勤'")=='0':
 sql('INSERT INTO hrm_attendance_group(name,employee_ids,dept_ids,open_point_card,open_wifi_card,shifts,rest,special_dates,points,wifis,deduct_rule,default_status,tenant_id) VALUES('+','.join([q('管材QA定位考勤'),q(json.dumps([employee])),q('[]'),'1','0',q(json.dumps([shift])),'0',q('[]'),q(json.dumps([{'name':'验收定位','address':'验收坐标','latitude':31.2304,'longitude':121.4737,'radius':500}])) ,q('[]'),q('{}'),'0',str(state['tenantId'])])+')')
sql('UPDATE hrm_attendance_group SET employee_ids='+q(str(employee))+',dept_ids='+q('')+' WHERE tenant_id='+str(state['tenantId'])+" AND name='管材QA定位考勤'")
attendance=worker.pipe('attendance');check('Mobile attendance uses native employee and shift',attendance['openPointCard'] and attendance['nextClock'] is not None)
check('Missing location accuracy is rejected',worker.pipe('attendance',{'latitude':31.2304,'longitude':121.4737},raw=True)['code']!=0)
check('Imprecise location is rejected',worker.pipe('attendance',{'latitude':31.2304,'longitude':121.4737,'accuracy':151},raw=True)['code']!=0)
check('Outside attendance radius is rejected',worker.pipe('attendance',{'latitude':0,'longitude':0,'accuracy':10},raw=True)['code']!=0)
worker.pipe('attendance',{'latitude':31.2304,'longitude':121.4737,'accuracy':10});check('Native mobile clock is persisted',any(t['clockTime'] for t in worker.pipe('attendance')['timeline']))
models=admin.call('/bpm/model/list')
if not any(m['key']=='hrm_attendance_leave' for m in models):admin.pipe('setup/leave-flow',{'reviewerUserId':admin.user})
check('Existing leave workflow is not overwritten',admin.pipe('setup/leave-flow',{'reviewerUserId':admin.user},raw=True)['code']==409)
day=(datetime.now()+timedelta(days=4+len(worker.pipe('leaves')))).date().isoformat();leave=worker.pipe('leaves',{'type':'调休','startTime':day+' 08:00:00','endTime':day+' 17:00:00','day':'1.00','reason':'验收调休'})
check('Leave application starts real Flowable approval',any(x['id']==leave and x.get('processInstanceId') for x in worker.pipe('leaves')))
check('Other worker cannot cancel a leave',outsider.pipe('leaves/cancel',{'id':leave,'reason':'not owner'},raw=True)['code']!=0)
tasks=admin.call('/bpm/task/todo-page?pageNo=1&pageSize=100&processDefinitionKey=hrm_attendance_leave')['list'];instance=next(x['processInstanceId'] for x in worker.pipe('leaves') if x['id']==leave)
task=next(t for t in tasks if t.get('processInstance',{}).get('id')==instance or t.get('processInstanceId')==instance)
admin.call('/bpm/task/approve',{'id':task['id'],'reason':'验收同意','variables':{},'nextAssignees':{}},method='PUT')
check('Approval result is written back to HRM attendance',next(x for x in worker.pipe('leaves') if x['id']==leave)['approvalStatus']==2)
check('WeCom secrets are never in settings response','secret' not in admin.pipe('settings')['config'])
check('Two-stage upgrade preserved previous payroll and production',admin.pipe('reports/'+accounts['reportId'])['status']=='ACCEPTED' and any(r['id']==accounts['payrunId'] and r['status']=='CONFIRMED' for r in admin.pipe('payruns')))
(ROOT/'.runtime/pipe-erp/extended-verification.json').write_text(json.dumps({'version':state['version'],'checks':checks,'count':len(checks)},ensure_ascii=False,indent=2),'utf8')
print('Completed '+str(len(checks))+' extended checks.',flush=True)
