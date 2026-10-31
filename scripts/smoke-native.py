"""Native AI/IoT integration checks against real persisted data and device protocol replies."""
from work_api import Api,ROOT,sql
from datetime import datetime,timedelta
import json,time,urllib.parse,urllib.request,urllib.error
admin=Api();demo=Api('demo');checks=[]
def check(name,condition=True):
    assert condition,name
    checks.append(name);print('PASS',name,flush=True)
def wait_for(fn,timeout=35):
    end=time.time()+timeout
    while time.time()<end:
        result=fn()
        if result:return result
        time.sleep(2)
    raise AssertionError('Timed out waiting for native state')

check('six enabled native experts',len(admin('/ai1/agent/simple-list?status=0'))>=6)
for kid in [1,2,3,4]:
    docs=admin(f'/ai1/knowledge/document/page?knowledgeBaseId={kid}&pageNo=1&pageSize=10')['list']
    check(f'knowledge {kid} vectorized',all(d['chunkCount']>0 for d in docs))
result=admin('/ai1/knowledge/search?id=1&query='+urllib.parse.quote('报销时限与附件'))
check('real vector search with document source',any('7 个工作日' in d['text'] and d.get('documentName') for d in result))
check('demo personal session permission','ai1:session:my' in demo('/system/auth/get-permission-info')['permissions'])
check('ordinary user cannot inspect another user session',demo('/ai1/session/message/my-list?sessionId=2',raw=True)['code']!=0)
check('ordinary user cannot read provider credentials',demo('/ai1/provider/page?pageNo=1&pageSize=10',raw=True)['code']!=0)
check('device secret redacted for ordinary user',not demo('/iot/device/get?id=1').get('deviceSecret'))
check('ordinary user cannot request device credentials',demo('/iot/device/get-auth-info?id=1',raw=True)['code']!=0)
overview=admin('/work/native-iot/overview')
check('25 native devices across 7 products',len(overview['devices'])==25 and len(overview['products'])==7)
check('MQTT devices have real measured properties',sum(bool(d['properties']) for d in overview['devices'])>=24)
times=[(datetime.now()-timedelta(hours=1)).strftime('%Y-%m-%d %H:%M:%S'),datetime.now().strftime('%Y-%m-%d %H:%M:%S')]
query=urllib.parse.urlencode([('deviceId','1'),('identifier','temperature'),('times[0]',times[0]),('times[1]',times[1])])
history=admin('/iot/device/property/history-list?'+query)
check('IoTDB historical measurements',len(history)>2)
admin('/iot/device/message/send',{'deviceId':10,'method':'thing.property.set','params':{'powerSwitch':1,'brightness':62}})
wait_for(lambda: any(p['identifier']=='brightness' and p.get('value')==62 for p in admin('/iot/device/property/get-latest?deviceId=10')))
log=admin('/iot/device/message/page?deviceId=10&method=thing.property.set&pageNo=1&pageSize=10')['list']
check('MQTT command reply recorded',any(m['reply'] and m['code']==0 for m in log))
admin('/iot/device/shadow/update-desired',{'deviceId':10,'desired':{'brightness':58}},method='PUT')
shadow=wait_for(lambda:(lambda s:s if s.get('reported',{}).get('brightness')==58 else None)(admin('/iot/device/shadow/get?deviceId=10')))
check('device shadow desired and reported synchronize',shadow['desired']['brightness']==58)
admin('/work/native-iot/scenario',{'kind':'temperature'})
wait_for(lambda:any(p['identifier']=='brightness' and p.get('value')==100 for p in admin('/iot/device/property/get-latest?deviceId=9')))
check('native threshold rule controls lighting')
for kind in ['power','smoke','access']:admin('/work/native-iot/scenario',{'kind':kind})
records=wait_for(lambda:(lambda d:d if len({r['configId'] for r in d})>=4 else None)(admin('/iot/alert-record/page?pageNo=1&pageSize=100')['list']))
check('native rules create different alarms')
alarm=next(a for a in records if a['configId']==2 and not a['processStatus'])
demo('/iot/alert-record/process',{'id':alarm['id'],'processRemark':'交付验收：已核对虚拟设备趋势并确认恢复'},method='PUT')
check('alarm processing persisted',admin('/iot/alert-record/get?id='+str(alarm['id']))['processStatus'])
events=admin('/work/video/demo_gate/events')
check('Frigate real person and zone events',any(e['label']=='person' and e['zones'] for e in events))
request=urllib.request.Request(admin.base+'/work/video/demo_gate/snapshot',headers=admin.headers)
with urllib.request.urlopen(request) as response:picture=response.read()
check('authenticated video frame returned',picture[:2]==b'\xff\xd8' and len(picture)>1000)
check('unknown tenant camera denied',admin('/work/video/unassigned-camera/events',raw=True)['code']!=0)
check('video events bridged into native alarms',int(sql('SELECT COUNT(*) FROM work_video_event WHERE delivered=1').strip())>0)
maintenance=json.loads((ROOT/'.runtime/native-maintenance.json').read_text('utf8'))
ota=admin('/iot/ota/task/record/page?firmwareId='+str(maintenance['firmwareId'])+'&pageNo=1&pageSize=100')['list']
check('OTA package verified and upgrade completed',any(r['status']==30 and r['progress']==100 for r in ota))
check('native memory archival ran',int(sql('SELECT COUNT(*) FROM ai1_memory WHERE deleted=0').strip())>0)
(ROOT/'.runtime/native-api-checks.json').write_text(json.dumps(checks,ensure_ascii=False,indent=2),'utf8')
print('Completed',len(checks),'native checks',flush=True)
