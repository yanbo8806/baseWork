"""Verify the native Xiaomi PDF task with an explicit first-page limit."""
import base64
import io
import json
import sys
import time
import uuid
from PIL import Image
from work_api import Api,ROOT
sys.stdout.reconfigure(encoding='utf8')
api=Api();image=Image.open(ROOT/'app/yudao-ui-admin-vue3/public/ocr-samples/archive-guide.png').convert('RGB')
stream=io.BytesIO();image.save(stream,'PDF',save_all=True,append_images=[image],resolution=110)
data={'name':'archive-guide-two-pages.pdf','content':base64.b64encode(stream.getvalue()).decode(),'task':'document','mode':'page','maxPages':1,'fields':[],'question':'','requestKey':str(uuid.uuid4())}
job=api('/work/ocr/jobs',data);print('Started native PDF OCR task',job['id'],flush=True)
for _ in range(120):
    job=api('/work/ocr/jobs/'+job['id'])
    if job['status']=='completed':break
    if job['status'] in ['failed','cancelled']:raise RuntimeError(job.get('error') or job['status'])
    time.sleep(3)
else:raise RuntimeError('PDF OCR timed out')
result=job['result'];assert result['pages']==1 and result['totalPages']==2,result
assert any('仅识别前1页' in w for w in result['warnings'])
assert '归档' in result['markdown']
(ROOT/'.runtime/ocr-pdf-verification.json').write_text(json.dumps({'id':job['id'],'pages':result['pages'],'totalPages':result['totalPages'],'warnings':result['warnings'],'markdown':result['markdown']},ensure_ascii=False,indent=2),'utf8')
print('PASS PDF OCR, first-page bound, total-page warning and Chinese text extraction',flush=True)
