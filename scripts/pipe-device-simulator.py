"""Send explicitly simulated equipment readings through the authenticated telemetry API; no machinery control."""
import argparse,json,urllib.request,uuid,time,random
from pathlib import Path
from datetime import datetime
p=argparse.ArgumentParser();p.add_argument('--config',required=True);p.add_argument('--samples',type=int,default=12);p.add_argument('--interval',type=float,default=2);p.add_argument('--fault-at',type=int,default=8);args=p.parse_args()
config=json.loads(Path(args.config).read_text('utf8'))
if config.get('mode')!='SIMULATED':raise ValueError('Only a gateway explicitly registered as SIMULATED may use this helper')
if not 1<=args.samples<=1000 or not 0.2<=args.interval<=30:raise ValueError('Bound sample count and interval')
for i in range(args.samples):
 payload={'eventKey':uuid.uuid4().hex,'observedAt':datetime.now().strftime('%Y-%m-%dT%H:%M:%S'),'outputCounter':(i+1)*10,'energyCounter':round((i+1)*0.6,2),'temperature':245 if i==args.fault_at else round(182+random.random()*8,2),'state':'FAULT' if i==args.fault_at else 'RUNNING'}
 request=urllib.request.Request(config['baseUrl'].rstrip('/')+'/admin-api/work/pipe-public/telemetry/'+config['gatewayId'],data=json.dumps(payload).encode(),headers={'Content-Type':'application/json','tenant-id':str(config['tenantId']),'X-Pipe-Device-Key':config['token']})
 result=json.load(urllib.request.urlopen(request,timeout=15))
 if result.get('code')!=0:raise RuntimeError(str(result.get('msg')))
 print('SIMULATED sample '+str(i+1)+' accepted; state='+payload['state'],flush=True)
 if i+1<args.samples:time.sleep(args.interval)
