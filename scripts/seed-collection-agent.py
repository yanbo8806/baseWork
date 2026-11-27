import json,subprocess
from work_api import Api,ROOT
api=Api();manifest=json.loads((ROOT/'.runtime/lowcode-demo.json').read_text(encoding='utf-8'));app=manifest['apps'][0]
credential=api('/work/forms/apps/'+app['id']+'/connector',{})
(ROOT/'.runtime/lowcode-connector-private.json').write_text(json.dumps(credential,indent=2),encoding='utf-8')
container='work-maxkb-demo-integrated-1'
subprocess.run(['docker','cp',str(ROOT/'extensions/maxkb-demo/seed_collection.py'),container+':/opt/work-demo/seed_collection.py'],check=True,capture_output=True)
result=subprocess.run(['docker','exec','-i',container,'python','/opt/work-demo/seed_collection.py'],input=json.dumps(credential).encode(),capture_output=True)
if result.returncode:print(result.stderr.decode('utf-8',errors='replace')[-2500:]);raise SystemExit(1)
value=json.loads(result.stdout.decode().splitlines()[-1]);(ROOT/'.runtime/lowcode-agent.json').write_text(json.dumps(value,indent=2),encoding='utf-8');print('Native MCP tool and editable collection agent created:',value['applicationId'])
