"""Fresh-role lifecycle checks on the new business, preserving useful demo records."""
import json,copy,uuid,urllib.request,time
from work_api import ROOT,Api
from composition_api import client
admin,suffix=client();folder=ROOT/'.runtime/appliance';file=folder/('canvas-demo'+suffix+'.json');state=json.loads(file.read_text('utf8'));accounts=json.loads((folder/('canvas-accounts'+suffix+'.json')).read_text('utf8'));checks=[]
def check(n,ok=True):assert ok,n;checks.append(n);print('PASS',n,flush=True)
def login(role):
 a=Api.__new__(Api);a.base=admin.base;a.headers={'Content-Type':'application/json','tenant-id':admin.headers['tenant-id']};r=a('/system/auth/login',{k:accounts[role][k] for k in ['username','password']});a.user=r['userId'];a.headers['Authorization']='Bearer '+r['accessToken'];return a
dev,employee,peer,reviewer=[login(r) for r in ['designer','employee','peer','reviewer']];base='/work/workspace/apps/'+state['app'];entry='/work/portal/apps/'+state['entry'];form='/work/portal/apps/'+state['formEntry']
model=dev(base+'/model');check('Developer publishes multi-page business',model['publishedVersion']>=1 and len(dev(base+'/model/runtime')['definition']['pages'])==4)
check('Ordinary employee can use but cannot edit model',employee(entry)['rights']['use'] and employee(base+'/model',{'revision':model['revision'],'definition':model['definition']},'PUT',raw=True)['code']==403)
check('Employee cannot view collection backend',employee(form+'/submissions',raw=True)['code']==403)
check('Reviewer can manage data but cannot design',reviewer(base+'/model')['canRead'] and not reviewer(base+'/model')['canDesign'])
check('Peer cannot see another employee record',state['employeeRow'] not in [r['id'] for r in peer(entry+'/entities/requests/rows')['items']])
check('Applicant sees completed native approval',next(r for r in employee('/work/portal/requests') if r['resource_id']==state['employeeRow'])['state']=='APPROVED')
# Version adjustment must leave the current employee page stable until publication.
old=dev(base+'/model/runtime')['definition'];draft=copy.deepcopy(model['definition']);target=next(e for e in draft['entities'] if e['key']=='requests')
if not any(f['key']=='review_note' for f in target['fields']):target['fields'].append({'key':'review_note','label':'执行反馈','type':'textarea','required':False})
m=dev(base+'/model',{'revision':model['revision'],'definition':draft},'PUT')
check('Draft edit does not alter published employee form',dev(base+'/model/runtime')['definition']==old)
check('Stale model revision rejected',dev(base+'/model',{'revision':model['revision'],'definition':draft},'PUT',raw=True)['code']==409)
dev(base+'/model/publish',{'revision':m['revision']});published=dev(base+'/model');check('Published adjustment reaches employee runtime',any(f['key']=='review_note' for e in employee(entry)['runtime']['definition']['entities'] if e['key']=='requests' for f in e['fields']))
bad=copy.deepcopy(published['definition']);next(e for e in bad['entities'] if e['key']=='requests')['fields']=[f for f in next(e for e in bad['entities'] if e['key']=='requests')['fields'] if f['key']!='name']
b=dev(base+'/model',{'revision':published['revision'],'definition':bad},'PUT');check('Release protects existing populated data fields',dev(base+'/model/publish',{'revision':b['revision']},raw=True)['code']==409)
dev(base+'/model/restore',{'version':published['publishedVersion'],'revision':b['revision']});check('Version restore creates safe editable draft',dev(base+'/model')['definition']==published['definition'])
check('Invalid amount cannot be submitted',employee(entry+'/entities/requests/rows',{'name':'错误输入','category':'经费申请','amount':-1,'date':'2026-11-26','description':'应被拒绝'},raw=True)['code']==400)
check('Invalid calendar date rejected',employee(entry+'/entities/requests/rows',{'name':'错误输入','category':'经费申请','amount':10,'date':'2026-02-30','description':'应被拒绝'},raw=True)['code']==400)
count=dev(base+'/entities/funds/rows')['total'];result=dev(base+'/entities/funds/import',[{'code':'INVALID','amount':1,'date':'2026-11-26','party':'应回滚'},{'code':'INVALID2'}],raw=True);check('Import is atomic on invalid row',result['code']!=0 and dev(base+'/entities/funds/rows')['total']==count)
for name,kind,data in [('人员资格核对','PROMOTION',{'leftSourceId':state['employeeSource'],'config':{'leftKey':'employee_no','rules':[{'field':'years','label':'任职年限','operator':'gte','value':2},{'field':'score','label':'绩效','operator':'gte','value':85}]}}),('人员数据一致性核对','DATA',{'leftSourceId':state['employeeSource'],'right':[{'employee_no':'RD001','name':'林晓（演示）'},{'employee_no':'OP002','name':'陈宇（演示）'},{'employee_no':'RD003','name':'周宁（演示）'}],'config':{'leftKey':'employee_no','rightKey':'employee_no','fields':[{'left':'name','right':'name','label':'姓名','type':'text'}]}}),('经费台账与流水核对','FUNDS',{'leftSourceId':state['fundSource'],'right':[{'code':'F001','amount':2400},{'code':'F002','amount':1200.30},{'code':'F004','amount':200}],'config':{'leftKey':'code','rightKey':'code','fields':[{'left':'amount','right':'amount','label':'金额','type':'amount'}],'tolerance':0}})]:
 key='check'+kind
 if key not in state:state[key]=dev(base+'/checks',{'title':name,'kind':kind,**data})['id']
 result=dev(base+'/checks/'+state[key]);check(kind+' stores real source snapshot and results',sum(result['result']['counts'].values())>0)
file.write_text(json.dumps(state,ensure_ascii=False,indent=2),'utf8')
check('Dataset derives from same authorized business records',dev(base+'/datasets/'+state['gradeDataset']+'/query')['total']==dev(base+'/entities/employees/rows')['total'])
# Scope downgrade and revocation are restored to exactly the previous grant set.
original=admin(entry+'/management')
try:
 grants=copy.deepcopy(original['grants']);grants=[g for g in grants if not(g['subjectType']=='USER' and g['subjectId']==employee.user)]
 admin(entry,{'revision':original['revision'],'name':original['name'],'description':original['description'],'accessMode':original['access_mode'],'grants':grants},'PUT')
 check('Revocation takes effect on bookmarked employee entry',employee(entry,raw=True)['code']==403)
finally:
 e=admin(entry+'/management');admin(entry,{'revision':e['revision'],'name':original['name'],'description':original['description'],'accessMode':original['access_mode'],'grants':original['grants']},'PUT')
check('Historical demo resources removed from current list',not any(x['id'] in json.loads((folder/('historical-cleanup'+suffix+'.json')).read_text('utf8'))['apps'] for x in admin('/work/workspace/bootstrap')['apps']))
(folder/('canvas-lifecycle'+suffix+'.json')).write_text(json.dumps({'checks':checks},ensure_ascii=False,indent=2),'utf8')
print('Completed',len(checks),'fresh lifecycle checks')
