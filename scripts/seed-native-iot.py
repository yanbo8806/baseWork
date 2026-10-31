"""Populate diverse fictional products via native APIs and export only simulator-owned identities."""
from work_api import Api,ROOT,sql,quote
import json

api=Api()
def ensure(path,data,match='name',listing=None):
    page=api(listing or path+'/page?pageNo=1&pageSize=100')
    rows=page.get('list',[]) if isinstance(page,dict) else page
    old=next((r for r in rows if r.get(match)==data.get(match)),None)
    if old:return old['id'],False
    result=api(path+'/create',data); print('Created',data.get(match),flush=True);return result,True

categories={}
for i,name in enumerate(['环境与安全','能源计量','楼宇控制','边缘网关']):
    categories[name]=ensure('/iot/product-category',{'name':name+'（演示）','sort':i,'status':0,'description':'Work 虚构设备类别'})[0]
groups=[]
for name in ['办公楼','设备机房','仓储区','施工区']:
    groups.append(ensure('/iot/device-group',{'name':name+'（演示）','status':0,'description':'虚构园区分区'})[0])

definitions=[
 ('environment','环境监测终端','环境与安全',0,[('temperature','环境温度','double','℃',-40,100,'r'),('humidity','相对湿度','double','%',0,100,'r'),('pm25','PM2.5','double','μg/m³',0,1000,'r'),('rssi','信号强度','int','dBm',-120,0,'r')]),
 ('meter','智能电表','能源计量',0,[('voltage','电压','double','V',0,500,'r'),('current','电流','double','A',0,100,'r'),('power','功率','double','kW',0,50,'r'),('energy','累计电量','double','kWh',0,100000,'r')]),
 ('light','照明控制器','楼宇控制',0,[('powerSwitch','开关','int','',0,1,'rw'),('brightness','亮度','int','%',0,100,'rw'),('power','照明功率','double','W',0,200,'r')]),
 ('access','门禁控制器','环境与安全',0,[('doorOpen','开门状态','int','',0,1,'rw'),('passCount','通行计数','int','人次',0,100000,'r'),('battery','备用电池','double','%',0,100,'r')]),
 ('gateway','边缘采集网关','边缘网关',2,[('cpuUsage','CPU 使用率','double','%',0,100,'r'),('memoryUsage','内存使用率','double','%',0,100,'r'),('uptime','运行时长','int','秒',0,99999999,'r')]),
 ('smoke','烟感探测终端','环境与安全',0,[('smoke','烟雾浓度','double','ppm',0,1000,'r'),('temperature','探测温度','double','℃',-40,100,'r'),('battery','电池电量','double','%',0,100,'r')]),
    ('camera','视频监测通道','环境与安全',0,[('frameRate','采集帧率','double','fps',0,60,'r'),('personCount','人员检测数','int','',0,100,'r')]),
]
products={};devices=[]
for kind,name,category,device_type,properties in definitions:
    key='work_demo_'+kind
    pid,new=ensure('/iot/product',{'name':name+'（演示）','productKey':key,'categoryId':categories[category],'deviceType':device_type,'netType':3,'protocolType':'mqtt','serializeType':'json','registerEnabled':False,'description':'自主虚拟设备，通过原生 MQTT 网关上报；不连接生产硬件'},match='productKey')
    products[kind]=pid
    existing=api('/iot/thing-model/list?productId='+str(pid))
    for identifier,label,typ,unit,lo,hi,access in properties:
        if any(x['identifier']==identifier for x in existing):continue
        prop={'identifier':identifier,'name':label,'accessMode':access,'required':False,'dataType':typ,'dataSpecs':{'dataType':typ,'min':str(lo),'max':str(hi),'step':'1' if typ=='int' else '0.1','precise':'1','unit':unit,'unitName':unit}}
        api('/iot/thing-model/create',{'productId':pid,'productKey':key,'identifier':identifier,'name':label,'type':1,'property':prop,'description':'虚拟设备可重复演示属性'})
    if not any(x['identifier']=='inspection' for x in existing):
        api('/iot/thing-model/create',{'productId':pid,'productKey':key,'identifier':'inspection','name':'设备自检','type':2,'service':{'identifier':'inspection','name':'设备自检','required':False,'callType':'async','inputParams':[],'outputParams':[]}})
    if kind in ['access','smoke','camera'] and not any(x['identifier']=='alert' for x in existing):
        api('/iot/thing-model/create',{'productId':pid,'productKey':key,'identifier':'alert','name':'设备异常事件','type':3,'event':{'identifier':'alert','name':'设备异常事件','required':False,'type':'alert','outputParams':[]}})
    product=api('/iot/product/get?id='+str(pid))
    if new:
        if product['status']==0:api(f'/iot/product/update-status?id={pid}&status=1',method='PUT')
    for index in range(1,2 if kind=='camera' else 5):
        dname=f'work_{kind}_{index:02}'
        did,_=ensure('/iot/device',{'deviceName':dname,'nickname':f'{name} · {index:02}（演示）','serialNumber':f'WORK-{kind.upper()}-{index:03}','productId':pid,'groupIds':[groups[(index-1)%4]],'latitude':31.2304+index*0.0004,'longitude':121.4737+list(products).index(kind)*0.0005},match='deviceName')
        device=api('/iot/device/get?id='+str(did))
        sql(f'INSERT IGNORE INTO work_native_demo_device (tenant_id,device_id) VALUES (1,{did})')
        devices.append({'id':did,'deviceName':dname,'productKey':key,'deviceSecret':device['deviceSecret'],'kind':kind,'productId':pid,'nickname':device['nickname']})
        if kind=='camera':sql(f"INSERT IGNORE INTO work_video_camera (tenant_id,camera_key,device_id,label) VALUES (1,'demo_gate',{did},'园区入口 · 演示素材')")

light=next(d for d in devices if d['kind']=='light')
scenarios=[('机房高温联动','environment','temperature','>','45',2),('能耗功率越限','meter','power','>','12',2),('烟感浓度阈值','smoke','smoke','>','80',2),('门禁异常事件','access','alert',None,None,3),('受限区域人员进入','camera','alert',None,None,3)]
rules=[]
for name,kind,identifier,operator,value,trigger_type in scenarios:
    device=next(d for d in devices if d['kind']==kind)
    trigger={'type':trigger_type,'productId':device['productId'],'deviceId':device['id'],'identifier':identifier,'operator':operator,'value':value,'conditionGroups':[]}
    actions=[{'type':100}]
    if kind=='environment':
        for key,value in [('powerSwitch','1'),('brightness','100')]:actions.append({'type':1,'productId':light['productId'],'deviceId':light['id'],'identifier':key,'params':value})
    rid,_=ensure('/iot/scene-rule',{'name':name+'（演示）','description':'原生可编辑规则；使用虚构设备上报触发','status':0,'triggers':[trigger],'actions':actions})
    if kind=='environment':
        rule=api('/iot/scene-rule/get?id='+str(rid))
        if any(a['type']==1 and not a.get('identifier') for a in rule['actions']):
            api('/iot/scene-rule/update',{**rule,'actions':actions},method='PUT')
    # Record-only alert configuration: no external recipients or unsolicited notifications.
    old=api('/iot/alert-config/page?pageNo=1&pageSize=100')['list']
    cfg=next((x for x in old if x['name']==name+'（演示）'),None)
    if not cfg:
        sql('INSERT INTO iot_alert_config (name,description,level,status,scene_rule_ids,receive_user_ids,receive_types,tenant_id,creator,updater) VALUES ('+','.join(quote(v) for v in [name+'（演示）','演示告警，仅平台内记录',1,0,str(rid),'','',1,'1','1'])+')')
    rules.append({'id':rid,'name':name,'deviceId':device['id'],'kind':kind})

# Simulator credentials are local deployment material, never committed or exposed by Work APIs.
(ROOT/'.runtime/native-devices.json').write_text(json.dumps([d for d in devices if d['kind']!='camera'],ensure_ascii=False,indent=2),'utf8')
(ROOT/'.runtime/native-iot.json').write_text(json.dumps({'products':products,'devices':[{k:v for k,v in d.items() if k!='deviceSecret'} for d in devices],'rules':rules},ensure_ascii=False,indent=2),'utf8')
print(f'Native IoT products, thing models, {len(devices)} devices and {len(rules)} rules ready',flush=True)
