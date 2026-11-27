import json,uuid
from composition_api import client
from work_api import ROOT,Api
admin,suffix=client();folder=ROOT/'.runtime/appliance';f=folder/('canvas-demo'+suffix+'.json');s=json.loads(f.read_text('utf8'));accounts=json.loads((folder/('canvas-accounts'+suffix+'.json')).read_text('utf8'));a=Api.__new__(Api);a.base=admin.base;a.headers={'Content-Type':'application/json','tenant-id':admin.headers['tenant-id']};r=a('/system/auth/login',{k:accounts['designer'][k] for k in ['username','password']});a.headers['Authorization']='Bearer '+r['accessToken']
if 'research' not in s:
 r=a('/work/workspace/apps/'+s['app']+'/research',{'title':'人才发展与培训经费调研报告','cutoff':'2026-11-26','documents':[s['document']],'sourceIds':[s['fundSource']],'datasetIds':[s['fundDataset']],'knowledgeIds':[s['knowledgeId']],'checkId':s['checkFUNDS'],'template':'综合资料调研报告','requirements':'根据资料和企业制度出正式中文报告，引用已有来源，解释50元差异和未达账项，不得编造结论。说明全部为虚构演示。','chapters':['调研背景和资料来源','培训需求与经费核对','差异依据和复核建议'],'includeAi':True,'requestKey':uuid.uuid4().hex});s['research']=r['id'];f.write_text(json.dumps(s,ensure_ascii=False,indent=2),'utf8')
r=a('/work/workspace/reports/'+s['research']);print(json.dumps({'status':r['status'],'error':r.get('error_message')},ensure_ascii=False))
