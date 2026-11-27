"""Build one fictional business through supported APIs and separate human roles."""
import json,secrets,uuid,copy
from work_api import ROOT,Api
from composition_api import client
admin,suffix=client();tenant=int(admin.headers['tenant-id']);folder=ROOT/'.runtime/appliance';file=folder/('canvas-demo'+suffix+'.json')
state=json.loads(file.read_text('utf8')) if file.exists() else {'tenant':tenant,'checks':[]}
def save():file.write_text(json.dumps(state,ensure_ascii=False,indent=2),'utf8')
def check(name,ok=True):assert ok,name;state['checks'].append(name);save();print('PASS',name,flush=True)
accountsFile=folder/('canvas-accounts'+suffix+'.json');accounts=json.loads(accountsFile.read_text('utf8')) if accountsFile.exists() else {}
roles=admin('/system/role/page?pageNo=1&pageSize=100')['list'];depts=admin('/system/dept/list');dept=next(d['id'] for d in depts if d.get('status',0)==0)
for code,label,menus in [('designer','业务开发员',[977000,976000,976001,976002,976003,976004,976005,976006,975000,975001,975002,975003,974000,974001,974002,974004]),('reviewer','业务负责人',[977000,976000,976001,976004,976006]),('employee','业务员工',[977000]),('peer','协作员工',[977000])]:
 role=next((r for r in roles if r['code']=='work_canvas_'+code),None);rid=role['id'] if role else admin('/system/role/create',{'name':'完整业务演示 · '+label,'code':'work_canvas_'+code,'sort':90,'status':0})
 admin('/system/permission/assign-role-menu',{'roleId':rid,'menuIds':menus})
 a=accounts.setdefault(code,{'username':'canvas'+code,'password':'Wk!'+secrets.token_hex(6)});found=admin('/system/user/page?username='+a['username']+'&pageNo=1&pageSize=10')['list'];u=next((u for u in found if u['username']==a['username']),None)
 uid=u['id'] if u else admin('/system/user/create',{**a,'nickname':label+'（演示）','deptId':dept,'postIds':[],'sex':0,'remark':'统一工作台完整业务验收，全部资料为虚构演示'})
 admin('/system/permission/assign-user-role',{'userId':uid,'roleIds':[rid]});a.update(id=uid,roleId=rid,deptId=dept)
accountsFile.write_text(json.dumps(accounts,ensure_ascii=False,indent=2),'utf8')
def login(role):
 a=Api.__new__(Api);a.base=admin.base;a.headers={'Content-Type':'application/json','tenant-id':str(tenant)};r=a('/system/auth/login',{k:accounts[role][k] for k in ['username','password']});a.user=r['userId'];a.headers['Authorization']='Bearer '+r['accessToken'];return a
designer=login('designer');employee=login('employee');reviewer=login('reviewer')
if 'app' not in state:state['app']=admin('/work/workspace/apps',{'name':'人才发展与经费协同'})['id'];save()
base='/work/workspace/apps/'+state['app']
if 'entry' not in state:
 entry=admin('/work/portal/apps',{'kind':'BUSINESS','resourceId':state['app']});state['entry']=entry['id'];save()
entry=admin('/work/portal/apps/'+state['entry']+'/management')
def grant(role,**rights):return {'subjectType':'USER','subjectId':accounts[role]['id'],'canUse':False,'canDesign':False,'canData':False,'canPublish':False,'useMode':'WRITE','dataScope':'OWN',**rights}
grants=[grant('designer',canDesign=True,canPublish=True,canData=True,dataScope='ALL'),grant('reviewer',canData=True,dataScope='ALL'),grant('employee',canUse=True),grant('peer',canUse=True)]
entry=admin('/work/portal/apps/'+state['entry'],{'revision':entry['revision'],'name':'人才发展与经费协同','description':'员工提出需求，负责人核对与审批，形成统计和规范报告。','accessMode':'INTERNAL','grants':grants},'PUT')
f=lambda key,label,kind='text',**kw:{'key':key,'label':label,'type':kind,'required':True,**kw}
definition={'entities':[
 {'key':'employees','name':'人员档案','fields':[f('employee_no','工号'),f('name','姓名'),f('department','部门','select',options=['研发部','运营部']),f('grade','职级','select',options=['P3','P4','P5']),f('years','任职年限','number',min=0),f('score','绩效分数','number',min=0,max=100),f('hours','培训学时','number',min=0),f('certificate','岗位证书')],'approval':{'enabled':False}},
 {'key':'requests','name':'调研与经费申请','fields':[f('name','申请事项'),f('category','业务类别','select',options=['培训调研','经费申请','晋升评审']),f('amount','申请金额','number',min=0),f('date','申请日期','date'),f('description','需求说明','textarea')],'approval':{'enabled':True,'approvers':[accounts['reviewer']['id']],'condition':{'enabled':False}}},
 {'key':'promotions','name':'晋升评审申请','fields':[f('employee_no','工号'),f('name','姓名'),f('current_grade','申请时职级'),f('target_grade','目标职级'),f('years','任职年限','number'),f('score','绩效分数','number'),f('hours','培训学时','number'),f('certificate','岗位证书')],'approval':{'enabled':False}},
 {'key':'funds','name':'资金台账','fields':[f('code','业务单号'),f('amount','金额','number'),f('date','日期','date'),f('party','交易对象')],'approval':{'enabled':False}}
],'pages':[]}
m=designer(base+'/model')
if not m['publishedVersion']:
 m=designer(base+'/model',{'revision':m['revision'],'definition':definition},'PUT');state['v1Revision']=m['revision'];save();check('Assigned developer creates four business tables through platform APIs')
 # Publishing and employee distribution are recorded in the browser next.
else:check('Existing new business ready for continued verification',True)
state['grants']=grants;state['accountsFile']=accountsFile.name;save()
admin('/work/workspace/tool-grants/'+str(accounts['designer']['id']),{'biRole':'AUTHOR','databaseRole':'DEVELOPER'},'PUT');admin('/work/workspace/tool-grants/'+str(accounts['reviewer']['id']),{'biRole':'VIEWER','databaseRole':'ANALYST'},'PUT')
check('Developer and reviewer receive separate professional tool roles')
print('New business ready for real browser publication',state['app'])
