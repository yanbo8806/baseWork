"""Advanced pipe demo acceptance: isolated local QA only, no client messages or hardware control."""
from pathlib import Path
import json,importlib.util,urllib.request,urllib.error,uuid,concurrent.futures
from datetime import datetime,timedelta
ROOT=Path(__file__).resolve().parents[1];FOLDER=ROOT/'.runtime/pipe-erp/instance'
spec=importlib.util.spec_from_file_location('pipe_manage',ROOT/'scripts/manage-standalone.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
folder,state=m.load_install(FOLDER);assert state['company']=='管材ERP验收企业' and state['port']==8190 and state['status']=='ready'
accounts=json.loads((ROOT/'.runtime/pipe-erp/qa-accounts.json').read_text('utf8'));assert accounts['purpose']=='pipe-erp-qa'
BASE='http://127.0.0.1:8190/admin-api';cmd=m.command(folder,state,Path(state['release']));sql=lambda v:m.sql(cmd,v);q=m.quoted;checks=[];key=lambda:uuid.uuid4().hex
class Api:
 def __init__(self,account=None):
  self.headers={'tenant-id':str(state['tenantId']),'Content-Type':'application/json'}
  if account:
   token=self.call('/system/auth/login',{k:account[k] for k in ('username','password')});self.user=token['userId'];self.headers['Authorization']='Bearer '+token['accessToken']
 def call(self,path,data=None,raw=False,method=None,headers=None):
  request=urllib.request.Request(BASE+path,data=None if data is None else json.dumps(data,ensure_ascii=False).encode(),headers=headers or self.headers,method=method)
  try:response=urllib.request.urlopen(request,timeout=120)
  except urllib.error.HTTPError as e:response=e
  result=json.load(response)
  if raw:return result
  if result.get('code')!=0:raise RuntimeError(path+' '+str(result.get('code'))+' '+str(result.get('msg')))
  return result['data']
 def adv(self,path,data=None,**kw):return self.call('/work/pipe/advanced/'+path,data,**kw)
 def upload(self,path,content,name,params=''):
  boundary=key();crlf=bytes([13,10]);body=('--'+boundary).encode()+crlf+('Content-Disposition: form-data; name="file"; filename="'+name+'"').encode()+crlf+b'Content-Type: application/octet-stream'+crlf+crlf+content+crlf+('--'+boundary+'--').encode()+crlf
  response=json.load(urllib.request.urlopen(urllib.request.Request(BASE+'/work/pipe/advanced/'+path+params,data=body,headers={**self.headers,'Content-Type':'multipart/form-data; boundary='+boundary}),timeout=90))
  if response.get('code')!=0:raise RuntimeError('Upload failed '+str(response.get('msg')))
  return response['data']
def check(name,ok=True):assert ok,name;checks.append(name);print('PASS '+name,flush=True)
admin=Api(json.loads((FOLDER/'bootstrap-admin.json').read_text('utf8')));worker=Api(accounts['worker']);outsider=Api(accounts['outsider']);public=Api()
# The customer package intentionally hides platform-level role-menu administration.
# Keep the worker account least-privileged and verify the administrator's effective
# permissions directly instead of modifying roles during acceptance.
boot=admin.call('/work/pipe/bootstrap');check('Advanced native menu permissions available',all(p in boot['permissions'] for p in ['trace','knowledge','capture']))
suffix=key()[:6]
issued=admin.adv('labels',{'reportId':accounts['reportId'],'count':2,'quantityPerLabel':1,'demo':True,'publicNote':'客户初步演示 · 合成数据','requestKey':key()})
code=issued[0]['codeValue'];label_id=issued[0]['identityId']
verified=public.call('/work/pipe-public/verify',{'code':code});check('Anonymous public verification finds registered batch',verified['status']=='REGISTERED' and verified['demo'])
check('Public projection contains no employee or customer data',not any(v in json.dumps(verified) for v in ['employee','salary','supplier','customer','pieceAmount']))
second=public.call('/work/pipe-public/verify',{'code':code});check('Repeated scan count increments',second['scanCount']==verified['scanCount']+1)
check('Unknown code is inconclusive',public.call('/work/pipe-public/verify',{'code':'0'*64})['status']=='UNKNOWN')
check('Worker cannot issue labels',worker.adv('labels',{'reportId':accounts['reportId']},raw=True)['code']==403)
check('Labels cannot exceed qualified quantity',admin.adv('labels',{'reportId':accounts['reportId'],'count':200,'quantityPerLabel':100,'demo':True,'requestKey':key()},raw=True)['code']!=0)
admin.adv('labels/'+label_id+'/revoke',{'reason':'验收撤销'});check('Revoked label remains visibly invalid',public.call('/work/pipe-public/verify',{'code':code})['status']=='REVOKED')
secret='管理专属标记'+suffix
doc=admin.adv('knowledge',{'title':'管材壁厚异常处置演示'+suffix,'version':'1.0','audience':'ALL','category':'质量制度','content':'管材壁厚不合格时，应隔离本批产品，通知质检复核并记录设备编号。复检通过并经库管确认后办理后续入库。以上为演示制度，现场执行以客户批准文件为准。'})
check('Draft knowledge not visible to workers',worker.adv('knowledge/'+doc,raw=True)['code']==403)
admin.adv('knowledge/'+doc+'/publish',{'revision':1})
restricted=admin.adv('knowledge',{'title':secret,'version':'1.0','audience':'MANAGEMENT','category':'内部','content':secret+' 仅限管理层阅读。'})
admin.adv('knowledge/'+restricted+'/publish',{'revision':1})
answer=worker.adv('knowledge/search',{'query':'管材壁厚不合格'});check('Knowledge answer cites published exact text',any(s['documentId']==doc and '隔离' in s['content'] for s in answer['sources']))
private_search=worker.adv('knowledge/search',{'query':secret});check('Knowledge search enforces audience before ranking',all(s['documentId']!=restricted and secret not in s['content'] for s in private_search['sources']))
check('Private original document download enforces audience',worker.adv('knowledge/'+restricted+'/source',raw=True)['code']==403)
check('Unknown knowledge query abstains',not worker.adv('knowledge/search',{'query':'zzxxyy1234589'})['sources'])
admin.adv('knowledge/'+doc+'/archive',{});check('Archived knowledge no longer retrieved',all(s['documentId']!=doc for s in worker.adv('knowledge/search',{'query':'管材壁厚不合格'})['sources']))
from urllib.parse import urlencode
uploaded=admin.upload('knowledge/upload','设备检修前应停机断电并挂牌，确认无残余能量后作业。'.encode('utf8'),'safety.txt','?'+urlencode({'title':'设备检修安全演示'+suffix,'version':'1.0','audience':'ALL','category':'设备'}));admin.adv('knowledge/'+uploaded+'/publish',{'revision':1})
indexed=False
for _ in range(12):
    indexed=any(s['documentId']==uploaded for s in worker.adv('knowledge/search',{'query':'设备检修安全演示'+suffix})['sources'])
    if indexed:break
    import time;time.sleep(0.5)
check('Uploaded document indexed',indexed)
with urllib.request.urlopen(urllib.request.Request(BASE+'/work/pipe/advanced/knowledge/'+uploaded+'/source',headers=worker.headers),timeout=90) as response:
 check('Published original file downloads unchanged with private caching',response.read().decode('utf8')=='设备检修前应停机断电并挂牌，确认无残余能量后作业。' and response.headers['Cache-Control']=='no-store')
customer=admin.call('/crm/customer/create',{'name':'演示华东管网'+suffix,'ownerUserId':admin.user,'level':2,'source':1,'industryId':1,'areaId':310000,'remark':'管材拓展演示合成客户'})
draft=admin.adv('captures',{'sourceType':'WECHAT_PASTE','transcript':'今天拜访演示华东管网'+suffix+'。客户需要管材样品。明天发送报价。'})['draft']
check('Authorized customer auto-matches into draft',draft['customerId']==customer)
check('Worker cannot access someone else capture',worker.adv('captures',raw=True)['code']==403)
next_time=(datetime.now()+timedelta(days=1)).strftime('%Y-%m-%d %H:%M:%S')
payload={'revision':1,'customerId':customer,'summary':draft['summary'],'nextAction':'发送报价和样品参数','nextTime':next_time}
followup=admin.adv('captures/'+draft['id']+'/confirm',payload);check('Confirmed draft creates native CRM followup',sql('SELECT biz_id FROM crm_follow_up_record WHERE id='+str(followup))==str(customer))
check('Confirm retry creates no duplicate followup',admin.adv('captures/'+draft['id']+'/confirm',payload)==followup)
check('CRM next contact reminder updated',sql('SELECT contact_next_time FROM crm_customer WHERE id='+str(customer))==next_time)
product=accounts['products']['pipe'];team=accounts['teamId'];erp_customer=boot['customers'][0]['id']
machine=int(sql('INSERT INTO mes_dv_machinery(name,code,status,tenant_id) VALUES('+q('拓展演示挤出机'+suffix)+','+q('ADV-'+suffix)+',1,'+str(state['tenantId'])+');SELECT LAST_INSERT_ID();').splitlines()[-1])
admin.adv('capacities',{'machineryId':machine,'productId':product,'unitsPerHour':100,'setupMinutes':30,'shiftStart':'08:00','shiftEnd':'20:00'})
order=admin.call('/work/pipe/orders',{'customerId':erp_customer,'items':[{'productId':product,'quantity':500,'unitPrice':10,'taxPercent':13}],'requestKey':key()});admin.call('/work/pipe/orders/'+str(order)+'/approve',{})
line=next(r for r in admin.call('/work/pipe/orders') if r['orderId']==order)['id'];day=(datetime.now()+timedelta(days=2)).date().isoformat()
sched=admin.adv('schedules',{'teamId':team,'startsAt':day+'T08:00:00','horizonDays':3,'items':[{'orderItemId':line,'quantity':100,'dueDate':day}]});proposed=admin.adv('schedules/'+sched)
check('Scheduling includes setup and capacity',proposed['result'][0]['endsAt'].endswith('09:30'))
check('Draft schedule does not create production plan',sql('SELECT COUNT(*) FROM work_pipe_plan WHERE order_item_id='+str(line))=='0')
check('Schedule requires material and crew confirmation',admin.adv('schedules/'+sched+'/confirm',{'revision':1},raw=True)['code']!=0)
admin.adv('schedules/'+sched+'/confirm',{'revision':1,'acknowledgeConstraints':True});admin.adv('schedules/'+sched+'/confirm',{'revision':1,'acknowledgeConstraints':True})
check('Confirmed schedule creates one native industry plan',sql('SELECT COUNT(*) FROM work_pipe_plan WHERE order_item_id='+str(line))=='1')
another=admin.adv('schedules',{'teamId':team,'startsAt':day+'T08:00:00','horizonDays':3,'items':[{'orderItemId':line,'quantity':100,'dueDate':day}]});
next_proposal=admin.adv('schedules/'+another)['result'][0]
# A compatible proposal may choose another free machine at 08:00. Only assert
# the invariant that a reused machine starts after the existing reservation.
same_machine=next_proposal.get('machineryId')==proposed['result'][0].get('machineryId')
check('Next proposal avoids existing equipment reservation',not same_machine or next_proposal['startsAt'].endswith('09:30'))
g=admin.adv('gateways',{'name':'模拟挤出机采集 '+suffix,'machineryId':machine,'mode':'SIMULATED','temperatureLimit':220,'responsibleUserId':admin.user})
sample={'eventKey':key(),'observedAt':datetime.now().strftime('%Y-%m-%dT%H:%M:%S'),'outputCounter':100,'energyCounter':12,'temperature':185,'state':'RUNNING'}
headers={**public.headers,'X-Pipe-Device-Key':g['token']};path='/work/pipe-public/telemetry/'+g['id']
check('Unauthenticated telemetry cannot write',public.call(path,sample,raw=True)['code']==403)
sample_id=public.call(path,sample,headers=headers);check('Device connector accepts authenticated samples',sample_id is not None)
check('Device retry is idempotent',public.call(path,sample,headers=headers)==sample_id)
check('Same sample key cannot rewrite readings',public.call(path,{**sample,'temperature':250},headers=headers,raw=True)['code']!=0)
public.call(path,{**sample,'eventKey':key(),'temperature':245,'state':'FAULT'},headers=headers)
latest=next(x for x in admin.adv('gateways') if x['id']==g['id'])['latest'];check('Latest same-second sample preserves arrival order',latest['state']=='FAULT' and latest['temperature']==245)
alarm=next(x for x in admin.adv('alarms') if x['gatewayId']==g['id']);task=admin.adv('alarms/'+alarm['id']+'/task',{});check('Telemetry alarm converts to maintenance task',any(x['id']==task for x in admin.call('/work/pipe/equipment-tasks')))
check('Simulated samples are labelled',all(x['sourceMode']=='SIMULATED' for x in admin.adv('gateways/'+g['id']+'/history')))
check('Device token is never returned in listings','tokenHash' not in json.dumps(admin.adv('gateways')))
check('Worker cannot read equipment data',worker.adv('gateways',raw=True)['code']==403)
admin.adv('gateways/'+g['id']+'/enabled',{'enabled':False});check('Disabled gateway rejects writes',public.call(path,{**sample,'eventKey':key()},headers=headers,raw=True)['code']!=0);admin.adv('gateways/'+g['id']+'/enabled',{'enabled':True})
result={'version':state['version'],'checks':checks,'count':len(checks)};(ROOT/'.runtime/pipe-erp/advanced-verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),'utf8')
(ROOT/'.runtime/pipe-erp/advanced-demo.json').write_text(json.dumps({'purpose':'pipe-erp-qa','label':issued[1],'scheduleId':another,'gatewayId':g['id'],'knowledgeId':uploaded,'customerId':customer,'customerName':'演示华东管网'+suffix},ensure_ascii=False,indent=2),'utf8')
print('Completed '+str(len(checks))+' advanced checks.',flush=True)
