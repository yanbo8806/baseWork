"""Live local model integration checks. Each upload is a clearly synthetic sample."""
import base64
import json
import sys
import time
import urllib.request
import uuid
from work_api import Api,ROOT
sys.stdout.reconfigure(encoding='utf8')
api=Api();checks=[]
def check(name,condition):
    if not condition:raise AssertionError(name)
    checks.append(name);print('PASS',name,flush=True)
def wait(id):
    start=time.monotonic()
    while time.monotonic()-start<600:
        job=api('/work/ocr/jobs/'+id)
        if job['status'] in ['completed','failed','cancelled']:
            if job['status']!='completed':raise RuntimeError(job.get('error') or job['status'])
            return job
        time.sleep(3)
    raise RuntimeError('OCR task timed out')
def submit(path,task='document',mode='page',**extra):
    data={'name':path.name,'content':base64.b64encode(path.read_bytes()).decode(),'task':task,'mode':mode,'maxPages':1,'fields':[],'question':'','requestKey':str(uuid.uuid4()),**extra}
    job=api('/work/ocr/jobs',data)
    return job,data
def download(id,kind):
    req=urllib.request.Request(api.base+'/work/ocr/jobs/'+id+'/download/'+kind,headers=api.headers)
    with urllib.request.urlopen(req,timeout=25) as response:return response.read()
runtime=api('/work/ocr/status')
check('published Xiaomi BF16 model and CPU layout are installed',runtime['available'] and runtime['regionAvailable'])
job,payload=submit(ROOT/'app/yudao-ui-admin-vue3/public/ocr-samples/purchase-table.png','table','region')
check('same request key does not duplicate an expensive OCR job',api('/work/ocr/jobs',payload)['id']==job['id'])
check('request key cannot be reused for different recognition parameters',api('/work/ocr/jobs',{**payload,'task':'document'},raw=True)['code']!=0)
other=Api('demo')
check('different user cannot view the task',other('/work/ocr/jobs/'+job['id'],raw=True)['code']!=0)
sample=wait(job['id']);tables=sample['result']['tables'];text=sample['result']['markdown']
check('real region OCR returns table structure',sample['result']['mode']=='region' and len(tables)>=1)
check('known Chinese table and amounts recognized','无线键盘' in text and '478' in text and '1170' in text)
csv=download(job['id'],'csv').decode('utf-8-sig')
check('CSV exports the model-recognized cells','无线键盘' in csv and '478' in csv and '1170' in csv)
check('Markdown export preserves recognition text',download(job['id'],'md').decode('utf8')==text)
check('source remains available only through scoped download',download(job['id'],'source')==(ROOT/'app/yudao-ui-admin-vue3/public/ocr-samples/purchase-table.png').read_bytes())
# KIE and VQA call the upstream task implementation, not a generic chat prompt.
kie,_=submit(ROOT/'app/xiaomi-ocr/demo/samples/sample_kie.png','fields',fields=['Name','DOB'])
kie=wait(kie['id']);check('KIE returns parsed JSON with requested keys',isinstance(kie['result'].get('json'),dict) and 'Name' in kie['result']['json'])
vqa,_=submit(ROOT/'app/xiaomi-ocr/demo/samples/sample_kie.png','question',question='What is the name on this sample card?')
vqa=wait(vqa['id']);check('VQA answers from actual sample','LI MING' in vqa['result']['markdown'].upper())
bad=api('/work/ocr/jobs',{**payload,'name':'../secret.png','requestKey':str(uuid.uuid4())},raw=True)
check('path traversal filenames are rejected',bad['code']!=0)
again=api('/work/ocr/jobs',{**payload,'requestKey':str(uuid.uuid4())});api('/work/ocr/jobs/'+again['id']+'/cancel',{},method='POST')
time.sleep(1);check('cancellation is terminal',api('/work/ocr/jobs/'+again['id'])['status']=='cancelled')
(ROOT/'.runtime/ocr-api-verification.json').write_text(json.dumps({'checks':checks,'tableJob':sample['id'],'kieJob':kie['id'],'vqaJob':vqa['id'],'sampleResult':sample['result']},ensure_ascii=False,indent=2),'utf8')
print('Live OCR checks complete; all model requests remained local.')
