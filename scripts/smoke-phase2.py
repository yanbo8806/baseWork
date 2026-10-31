"""Real HTTP checks for simulations, mobile persistence, tenant boundaries and model generation."""
from pathlib import Path
import argparse,json,time,urllib.request,urllib.error,uuid
from datetime import datetime,timedelta
from concurrent.futures import ThreadPoolExecutor
ROOT=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser();parser.add_argument('--ai',action='store_true');args=parser.parse_args()
accounts=json.loads((ROOT/'.runtime/demo-accounts.json').read_text('utf8'))
BASE='http://localhost:8080/admin-api'
results=[]
def call(path,data=None,method=None,token=None,tenant=1,expected=0):
 h={'Content-Type':'application/json','tenant-id':str(tenant)}
 if token:h['Authorization']='Bearer '+token
 req=urllib.request.Request(BASE+path,headers=h,method=method,data=None if data is None else json.dumps(data,ensure_ascii=False).encode())
 try:r=urllib.request.urlopen(req,timeout=35)
 except urllib.error.HTTPError as e:r=e
 d=json.load(r)
 if expected is None:return d
 assert d['code']==expected,(path,d['code'],d.get('msg'))
 return d['data']
def login(which):
 a=accounts[which];return call('/system/auth/login',{'username':a['username'],'password':a['password']})['accessToken']
admin=login('admin');demo=login('demo')
def check(name,condition=True):
 assert condition,name
 results.append(name);print('PASS',name,flush=True)
devices=call('/work/iot/devices',token=admin);check('24 seeded virtual devices',len(devices)==24)
device=devices[0]['id']
call('/work/iot/devices/'+str(device)+'/scenario',{'mode':'offline'},token=admin)
detail=call('/work/iot/devices/'+str(device),token=admin);check('offline scenario persisted',detail['status']=='offline')
alarms=call('/work/iot/alarms',token=admin);a=next(x for x in alarms if x['deviceId']==device and x['kind']=='offline')
call('/work/iot/alarms/'+str(a['id'])+'/acknowledge',{'note':'自动验收：已安排排查'},token=admin)
check('alarm acknowledged',next(x for x in call('/work/iot/alarms',token=admin) if x['id']==a['id'])['status']=='acknowledged')
call('/work/iot/devices/'+str(device)+'/scenario',{'mode':'recover'},token=admin)
check('recovery closes offline alarm',any(x['id']==a['id'] and x['status']=='resolved' for x in call('/work/iot/alarms?status=all',token=admin)))
call('/work/iot/devices/'+str(device)+'/scenario',{'mode':'traffic'},token=admin)
check('traffic threshold creates alarm',any(x['deviceId']==device and x['kind']=='traffic' for x in call('/work/iot/alarms',token=admin)))
call('/work/iot/devices/'+str(device)+'/scenario',{'mode':'recover'},token=admin)
before=call('/work/iot/devices/'+str(device),token=admin)['telemetry']
time.sleep(12)
after=call('/work/iot/devices/'+str(device),token=admin)['telemetry']
check('scheduled telemetry advances without browser writes',after[0]['reportedAt']!=before[0]['reportedAt'])
cs=call('/work/mobile/customers',token=admin)['list'];cid=cs[0]['id']
content='H5接口验收-'+uuid.uuid4().hex[:8]+'：已确认需求，下次演示方案。'
visit={'customerId':cid,'content':content,'nextTime':(datetime.now()+timedelta(days=2)).strftime('%Y-%m-%d 09:00:00'),'requestKey':uuid.uuid4().hex}
with ThreadPoolExecutor(max_workers=2) as pool:ids=list(pool.map(lambda _:call('/work/mobile/visits',visit,token=admin),[1,2]))
check('duplicate mobile visit creates one record',ids[0]==ids[1])
crm=call(f'/crm/follow-up-record/page?pageNo=1&pageSize=10&bizType=2&bizId={cid}',token=admin)
check('mobile visit visible in native CRM',any(x['id']==ids[0] and content in x['content'] for x in crm['list']))
check('nonowner cannot read admin customer',call('/work/mobile/customers/'+str(cid),token=demo,expected=None)['code']==403)
check('nonowner cannot write visit',call('/work/mobile/visits',{**visit,'requestKey':uuid.uuid4().hex},token=demo,expected=None)['code']==403)
check('cross-tenant IoT token rejected',call('/work/iot/devices',token=admin,tenant=121,expected=None)['code']!=0)
check('anonymous mobile and AI rejected',call('/work/mobile/customers',expected=None)['code']!=0 and call('/work/ai/reports',expected=None)['code']!=0)
check('demo role can view IoT',call('/work/iot/summary',token=demo)['total']==24)
if args.ai:
 status=call('/work/ai/status',token=admin);check('real model available',status['available'])
 rid=call('/work/ai/reports',{'kind':'analysis','question':'请分析当前客户数、销售订单金额和商机阶段，给出两条下一步建议。'},token=admin)
 check('AI report belongs to caller',call('/work/ai/reports/'+str(rid),token=demo,expected=None)['code']==403)
 deadline=time.time()+230
 while time.time()<deadline:
  report=call('/work/ai/reports/'+str(rid),token=admin)
  if report['status'] in ['completed','failed']:break
  time.sleep(4)
 check('actual model generated report',report['status']=='completed' and len(report['answer'])>60)
 check('model usage recorded',report['completionTokens']>0 and report['durationMs']>0)
 check('authorized facts saved separately',report['snapshot']['business']['customers']==call('/work/dashboard',token=admin)['customers'])
 (ROOT/'.runtime/ai-demo-report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
 print('AI seconds',round(report['durationMs']/1000,1),'output tokens',report['completionTokens'],flush=True)
(ROOT/('.runtime/phase2-api-ai.json' if args.ai else '.runtime/phase2-api.json')).write_text(json.dumps({'checks':results,'visitId':ids[0]},ensure_ascii=False,indent=2),encoding='utf8')
print('Completed',len(results),'checks',flush=True)
