"""Actual local model inference, review gating, source retention and duplicate protection."""
from pathlib import Path
import importlib.util,json,uuid,time,hashlib
spec=importlib.util.spec_from_file_location('client',Path(__file__).with_name('pipe-customer-client.py'));c=importlib.util.module_from_spec(spec);spec.loader.exec_module(c)
a=c.admin();checks=[];out=c.ROOT/'.runtime/pipe-erp/customer';image=(out/'incoming-ledger.png').read_bytes()
def check(name,ok=True):assert ok,name;checks.append(name);print('PASS '+name,flush=True)
status=a.pipe('quality-scan/status');check('Real OCR and page-layout models are available',status['available'] and status['regionAvailable'])
job=a.upload('quality-scan?kind=INCOMING&requestKey='+uuid.uuid4().hex,image,'incoming-ledger.png');id=job['id'];print('Recognition submitted '+id,flush=True)
started=time.monotonic()
while True:
 result=a.pipe('quality-scan/'+id)
 if result['status'] in ['completed','failed','cancelled']:break
 if time.monotonic()-started>620:raise RuntimeError('OCR timed out')
 time.sleep(3)
check('Real model completes ledger image',result['status']=='completed')
check('Ledger recognition contains structured candidates',len(result['rows'])>0)
row=next(r for r in result['rows'] if r['values'].get('supplierBatch')=='DEMO-1121');v=row['values']
check('Fixture batch and quantities recognized correctly',float(v['sampleQty'])==10 and float(v['sampleDefectQty'])==2 and v['result']=='FAIL')
qa=json.loads((c.ROOT/'.runtime/pipe-erp/qa-accounts.json').read_text('utf8'));w=c.Api(qa['worker'])
check('Worker cannot access another user scan',w.pipe('quality-scan/'+id,raw=True)['code']!=0)
line=a.pipe('purchase-lines')[0];body={**v,'purchaseItemId':line['id'],'defectNote':'杂质超标','disposition':'隔离复检','scanId':id,'scanRowKey':row['key'],'scanReviewed':False}
check('Recognition cannot enter ledger without human review',a.pipe('incoming-inspections',body,raw=True)['code']!=0)
body['scanReviewed']=True;record=a.pipe('incoming-inspections',body)
check('Reviewed candidate becomes real incoming inspection',any(r['id']==record and r['supplierBatch']=='DEMO-1121' for r in a.pipe('incoming-inspections')))
attachments=a.pipe('attachments?type=incoming&id='+record);check('Nonconforming ledger preserves source attachment',len(attachments)==1)
check('Same recognized row cannot create duplicate inspection',a.pipe('incoming-inspections',body,raw=True)['code']!=0)
check('Original image survives review unchanged',hashlib.sha256(a.download('quality-scan/'+id+'/source')).digest()==hashlib.sha256(image).digest())
evidence={'version':c.state['version'],'count':len(checks),'checks':checks,'scanId':id,'recordId':record,'durationSeconds':round(time.monotonic()-started,2),'candidate':v,'fixture':'synthetic printed ledger; not customer handwriting accuracy benchmark'}
(out/'ocr-verification.json').write_text(json.dumps(evidence,ensure_ascii=False,indent=2),'utf8');print('Completed '+str(len(checks))+' real OCR checks.')
