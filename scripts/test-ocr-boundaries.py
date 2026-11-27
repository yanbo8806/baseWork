"""Read-only regression of tenant/user access and local worker listener boundary."""
import json
import subprocess
import sys
from work_api import Api,ROOT
sys.stdout.reconfigure(encoding='utf8')
api=Api();job=json.loads((ROOT/'.runtime/ocr-api-verification.json').read_text('utf8'))['tableJob'];checks=[]
def check(name,ok):
    assert ok,name
    checks.append(name);print('PASS',name,flush=True)
other=Api('demo')
check('another platform user cannot read OCR result',other('/work/ocr/jobs/'+job,raw=True)['code']!=0)
entries=json.loads((ROOT/'.runtime/module-tenants.json').read_text('utf8'))['tenants']
def login(entry):
    c=Api.__new__(Api);c.base=api.base;c.headers={'Content-Type':'application/json','tenant-id':str(entry['id'])}
    token=c('/system/auth/login',{'username':entry['username'],'password':entry['password']})
    c.headers['Authorization']='Bearer '+token['accessToken'];return c
ai=login(next(e for e in entries if e['code']=='ai'));mall=login(next(e for e in entries if e['code']=='mall'))
check('AI tenant can open local OCR status',ai('/work/ocr/status')['available'])
check('AI tenant cannot access platform OCR document',ai('/work/ocr/jobs/'+job,raw=True)['code']!=0)
check('mall-only tenant cannot access OCR module',mall('/work/ocr/status',raw=True)['code']!=0)
for name in ['work-workbench-ocr-inference-1','work-workbench-ocr-worker-1']:
    info=json.loads(subprocess.check_output(['docker','inspect',name]))[0]
    check(name+' has no host-published ports',not info['HostConfig'].get('PortBindings'))
output=subprocess.check_output(['docker','exec','work-workbench-ocr-worker-1','python','-c',"import httpx;r=httpx.get('http://127.0.0.1:8012/jobs');print(r.status_code)"]).decode().strip()
check('private worker refuses unauthenticated access',output=='401')
output=subprocess.check_output(['docker','exec','work-workbench-ocr-worker-1','python','-c',"import sys;sys.path.insert(0,'/opt/xiaomi-ocr/skills/xiaomi-ocr');import mcp_ocr_server as m;\ntry:m._local_url('https://outside.example/v1')\nexcept RuntimeError:print('REJECTED')"]).decode().strip()
check('upstream MCP refuses non-loopback inference',output=='REJECTED')
(ROOT/'.runtime/ocr-boundaries.json').write_text(json.dumps({'checks':checks},ensure_ascii=False,indent=2),'utf8')
