import json,uuid,copy
from work_api import Api,ROOT,sql,quote
admin=Api();demo=Api('demo');m=json.loads((ROOT/'.runtime/appliance/composition-demo.json').read_text('utf8'));base='/work/workspace/apps/'+m['appId'];checks=[]
def check(n,v):assert v,n;checks.append(n);print('PASS',n,flush=True)
def no(path,data=None,method=None):return demo(path,data,method,raw=True)['code']!=0
old=admin(base+'/members');prior=next((r for r in old if r['userId']==demo.user),None)
try:
 check('Unassigned member cannot view shared source',no(base+'/sources'))
 admin(base+'/members/'+str(demo.user),{'role':'VIEWER','rowScope':'ALL'},'PUT');check('Viewer cannot create sources',no(base+'/sources',{'name':'越权','kind':'FORM','definition':{'formId':m['formId']}}));check('Viewer cannot import data',no(base+'/data-import',{'sourceId':m['sourceId'],'entity':'applications','mapping':[{'target':'name','source':'name'}]}));check('Shared form still requires original form authorization',no(base+'/sources/'+m['sourceId']+'/preview'))
 admin(base+'/members/'+str(demo.user),{'role':'EDITOR','rowScope':'OWN'},'PUT');data=demo(base+'/sources/'+m['employeeSourceId']+'/preview');check('Own-row source excludes administrator records',data['total']==0)
 source=next((r for r in admin(base+'/sources') if r['name']=='培训证明数据库'),None)
 if not source:source=admin(base+'/sources',{'name':'培训证明数据库','kind':'DATABASE','definition':{'table':'training_evidence','key':'id','fields':['employee_no','course','hours','certificate'],'tenantField':'tenant_id','ownerField':'owner_id'}})
 data=demo(base+'/sources/'+source['id']+'/preview');check('Shared database applies tenant and owner predicates',data['total']==1 and data['items'][0]['employee_no']=='EMP002')
 check('Non-admin cannot share arbitrary database tables',no(base+'/sources',{'name':'绕过','kind':'DATABASE','definition':{'table':'training_evidence','key':'id','fields':['id']}}))
 admin(base+'/members/'+str(demo.user),{'role':'REMOVE','rowScope':'ALL'},'PUT');check('Revoked access immediately blocks dataset query',no(base+'/datasets/'+m['datasetId']+'/query'))
 denied=admin(base+'/flows',{'name':'不安全流程','enabled':True,'definition':{'steps':[{'type':'UPDATE','entity':'employees'}]}},raw=True);check('Write action without approval rejected',denied['code']==400)
 (ROOT/'.runtime/appliance/composition-boundary-evidence.json').write_text(json.dumps({'checks':checks,'databaseSourceId':source['id']},ensure_ascii=False,indent=2),'utf8')
finally:
 admin(base+'/members/'+str(demo.user),{'role':prior['role'] if prior else 'REMOVE','rowScope':prior['rowScope'] if prior else 'ALL'},'PUT')
