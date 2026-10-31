"""Configure repeatable native maintenance demonstrations via upstream APIs."""
from work_api import Api,ROOT,sql
import json
api=Api()
config=json.loads((ROOT/'.runtime/native-iot.json').read_text('utf8'))
pid=config['products']['light']
name='照明演示固件 1.1.0'
existing=api('/iot/ota/firmware/page?pageNo=1&pageSize=100')['list']
firmware=next((f for f in existing if f['name']==name),None)
fid=firmware['id'] if firmware else api('/iot/ota/firmware/create',{'name':name,'version':'1.1.0','productId':pid,'fileUrl':'http://web/demo-firmware/work-light-1.1.0.json','description':'仅供 Work 虚拟设备验证摘要并演示升级'})
tasks=api(f'/iot/ota/task/page?pageNo=1&pageSize=100&firmwareId={fid}')['list']
name='照明灰度升级（演示）'
task=next((t for t in tasks if t['name']==name),None)
tid=task['id'] if task else api('/iot/ota/task/create',{'name':name,'description':'只升级虚构照明控制器 04；其余设备可供再次演示','firmwareId':fid,'deviceScope':2,'deviceIds':[next(d['id'] for d in config['devices'] if d['deviceName']=='work_light_04')]})
(ROOT/'.runtime/native-maintenance.json').write_text(json.dumps({'firmwareId':fid,'taskId':tid}),'utf8')
print('Native firmware and OTA task ready',fid,tid)
