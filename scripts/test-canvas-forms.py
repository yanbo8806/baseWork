"""Adversarial form checks do not submit a successful promotion or duplicate workflow."""
import json,uuid
from work_api import ROOT,Api
from composition_api import client
admin,suffix=client();folder=ROOT/'.runtime/appliance';state=json.loads((folder/('canvas-demo'+suffix+'.json')).read_text('utf8'));accounts=json.loads((folder/('canvas-accounts'+suffix+'.json')).read_text('utf8'))
def login(role):
 a=Api.__new__(Api);a.base=admin.base;a.headers={'Content-Type':'application/json','tenant-id':admin.headers['tenant-id']};r=a('/system/auth/login',{k:accounts[role][k] for k in ['username','password']});a.headers['Authorization']='Bearer '+r['accessToken'];return a
e=login('employee');p=login('peer');path='/work/portal/apps/'+state['formEntry']+'/form';page=e(path);checks=[]
answers={'employee_no':'OP002','name':'陈宇（演示）','current_grade':'P3','target_grade':'P4','years':1,'score':78,'hours':12,'certificate':'待补充','urgent':True}
def check(n,ok):assert ok,n;checks.append(n);print('PASS',n)
payload={'version':page['version'],'nonce':page['nonce'],'requestKey':uuid.uuid4().hex,'answers':answers}
check('Required conditional explanation checked by server',e(path,payload,raw=True)['code']==400)
bad={**payload,'answers':{**answers,'reason':'演示','score':500}};check('Numeric maximum checked by server',e(path,bad,raw=True)['code']==400)
bad={**payload,'answers':{**answers,'reason':'演示','target_grade':'ROOT'}};check('Unlisted select value rejected',e(path,bad,raw=True)['code']==400)
check('Internal form backend unavailable to other ordinary employee',p('/work/forms/apps/'+state['form'],raw=True)['code']==403)
check('Published collection includes all configured control types',{'input','inputNumber','select','radio','checkbox','datePicker','rate','switch'}<=set(r['type'] for r in page['schema']['rules']))
(folder/('canvas-forms'+suffix+'.json')).write_text(json.dumps({'checks':checks},ensure_ascii=False,indent=2),'utf8')
