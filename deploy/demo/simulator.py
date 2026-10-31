"""Virtual devices use the real native MQTT gateway. No writes to native telemetry tables."""
import hashlib,hmac,json,math,os,threading,time,urllib.request
from pathlib import Path
import paho.mqtt.client as mqtt

DEVICES=Path('/work/devices.json')
STATE=Path('/state/runtime.json')
lock=threading.RLock()
states={}
if STATE.exists():
    try:states=json.loads(STATE.read_text())
    except (ValueError,OSError):pass

def persist():
    STATE.parent.mkdir(exist_ok=True)
    temporary=STATE.with_suffix('.tmp')
    temporary.write_text(json.dumps(states))
    temporary.replace(STATE)

class Device:
    def __init__(self,config):
        self.config=config;self.kind=config['kind'];self.name=config['deviceName'];self.prefix=f"/sys/{config['productKey']}/{self.name}/"
        self.state=states.setdefault(self.name,{'powerSwitch':0,'brightness':45,'doorOpen':0,'energy':120.0,'version':'1.0.0'})
        cid=config['productKey']+'.'+self.name
        content='clientId'+cid+'deviceName'+self.name+'deviceSecret'+config['deviceSecret']+'productKey'+config['productKey']
        password=hmac.new(config['deviceSecret'].encode(),content.encode(),hashlib.sha256).hexdigest()
        self.client=mqtt.Client(mqtt.CallbackAPIVersion.VERSION2,client_id=cid)
        self.client.username_pw_set(self.name+'&'+config['productKey'],password)
        self.client.on_connect=self.connected;self.client.on_message=self.message
        self.client.reconnect_delay_set(2,30)
        self.client.connect_async(os.environ.get('MQTT_HOST','gateway'),1883,keepalive=45)
        self.client.loop_start()
    def publish(self,method,params=None,reply=None):
        message={'requestId':str(time.time_ns()),'method':method}
        if reply:
            message.update(requestId=reply['requestId'],code=0,data=params or {},msg='虚拟设备执行成功')
        else:message['params']=params or {}
        self.client.publish(self.prefix+method.replace('.','/')+('_reply' if reply else ''),json.dumps(message,ensure_ascii=False),qos=1)
    def connected(self,client,userdata,flags,reason,properties):
        if reason.is_failure:print(self.name,'connection rejected',reason,flush=True);return
        for topic in ['thing/property/set','thing/service/invoke','thing/ota/upgrade','thing/shadow/update','thing/shadow/update_reply']:
            client.subscribe(self.prefix+topic,qos=1)
        self.publish('thing.state.update',{'state':1})
        print(self.name,'connected',flush=True)
    def message(self,client,userdata,msg):
        try:
            data=json.loads(msg.payload);method=data.get('method');params=data.get('params') or {}
            if data.get('code') is not None:
                if method=='thing.shadow.update' and data.get('code')==0:
                    desired=(data.get('data') or {}).get('state',{}).get('desired',{})
                    if desired:
                        with lock:
                            self.state.update({k:int(v) for k,v in desired.items() if k in ['powerSwitch','brightness','doorOpen']})
                            persist();self.report()
                return
            with lock:
                if method=='thing.property.set':
                    params=params.get('properties',params)
                    params={k:int(v) for k,v in params.items() if k in ['powerSwitch','brightness','doorOpen']}
                    self.state.update({k:v for k,v in params.items() if k in ['powerSwitch','brightness','doorOpen']})
                    persist();self.publish(method,params,reply=data);self.report()
                elif method=='thing.service.invoke':
                    self.publish(method,{'identifier':params.get('identifier'),'outputParams':{}},reply=data)
                elif method=='thing.ota.upgrade':
                    threading.Thread(target=self.upgrade,args=(params,),daemon=True).start()
                elif method=='thing.shadow.update':
                    desired=params.get('state',{}).get('desired',{})
                    self.state.update({k:v for k,v in desired.items() if k in ['powerSwitch','brightness','doorOpen']})
                    persist();self.report()
            print(self.name,'handled',method,flush=True)
        except Exception as error:print(self.name,'message error',str(error),flush=True)
    def upgrade(self,params):
        version=params.get('version','')
        try:
            # Only a local demonstration package is accepted by these virtual devices.
            if not params.get('fileUrl','').startswith('http://web/demo-firmware/'):raise ValueError('Only local demo firmware accepted')
            with urllib.request.urlopen(params['fileUrl'],timeout=15) as response:payload=response.read(1024*1024)
            algorithm=params.get('fileDigestAlgorithm','SHA256').lower().replace('-','')
            if hashlib.new(algorithm,payload).hexdigest().lower()!=params.get('fileDigestValue','').lower():raise ValueError('Firmware checksum mismatch')
            for progress in [10,40,75,100]:
                self.publish('thing.ota.progress',{'version':version,'status':20 if progress<100 else 30,'progress':progress,'description':'虚拟设备校验并演示升级'})
                time.sleep(2)
            with lock:self.state['version']=version;persist()
        except Exception as error:self.publish('thing.ota.progress',{'version':version,'status':40,'progress':0,'description':str(error)})
    def report(self):
        t=time.time();n=int(self.name.rsplit('_',1)[1]);wave=math.sin(t/55+n)
        if self.kind=='environment':props={'temperature':round(26+wave*3+n/4,1),'humidity':round(52+wave*9,1),'pm25':round(25+wave*8,1),'rssi':-50-n*3}
        elif self.kind=='meter':
            self.state['energy']+=0.009
            props={'voltage':round(220+wave*3,1),'current':round(5+n+wave,1),'power':round(1.2+n/3+wave/4,2),'energy':round(self.state['energy'],3)}
        elif self.kind=='light':props={'powerSwitch':int(self.state['powerSwitch']),'brightness':int(self.state['brightness']),'power':round(self.state['brightness']*0.6*self.state['powerSwitch'],1)}
        elif self.kind=='access':props={'doorOpen':int(self.state['doorOpen']),'passCount':int(t/300)%1000+n,'battery':97.5-n}
        elif self.kind=='gateway':props={'cpuUsage':round(18+wave*6,1),'memoryUsage':round(38+wave*4,1),'uptime':int(t)%1000000}
        else:props={'smoke':round(8+wave*3,1),'temperature':round(25+wave*2,1),'battery':95.0-n}
        self.publish('thing.property.post',props)
        if self.kind in ['light','access']:
            self.publish('thing.shadow.update',{'method':'update','state':{'reported':props}})

while not DEVICES.exists():time.sleep(5)
devices=[Device(config) for config in json.loads(DEVICES.read_text('utf8'))]
while True:
    for device in devices:
        if device.client.is_connected():
            with lock:device.report()
    with lock:persist()
    Path('/state/heartbeat').write_text(str(time.time()))
    time.sleep(10)
