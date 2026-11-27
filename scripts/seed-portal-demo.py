"""Create distinct fictional role demonstrations without changing existing customer grants."""
import json,secrets,uuid,copy
from work_api import Api,ROOT
from composition_api import client
admin,suffix=client();tenant=int(admin.headers['tenant-id']);folder=ROOT/'.runtime/appliance'
accounts_file=folder/('portal-accounts'+suffix+'.json');accounts=json.loads(accounts_file.read_text('utf8')) if accounts_file.exists() else {}
roles=admin('/system/role/page?pageNo=1&pageSize=100')['list'];depts=admin('/system/dept/list');dept=next((d['id'] for d in depts if d.get('status',0)==0),None)
if dept is None:dept=admin('/system/dept/create',{'name':'应用演示团队','parentId':0,'sort':88,'status':0})
for code,label,menus in [('employee','员工使用',[977000]),('designer','应用设计',[977000,976000,976001,975000,975001,975002,974000,974001,974004]),('data','数据管理员',[977000,976000,976001,976004])]:
 role=next((r for r in roles if r['code']=='portal_demo_'+code),None);rid=role['id'] if role else admin('/system/role/create',{'name':'演示 · '+label,'code':'portal_demo_'+code,'sort':88,'status':0})
 admin('/system/permission/assign-role-menu',{'roleId':rid,'menuIds':menus})
 account=accounts.setdefault(code,{'username':'portal'+code,'password':'Wk!'+secrets.token_hex(6)})
 users=admin('/system/user/page?username='+account['username']+'&pageNo=1&pageSize=10')['list'];user=next((u for u in users if u['username']==account['username']),None)
 uid=user['id'] if user else admin('/system/user/create',{**account,'nickname':label+'（演示）','deptId':dept,'postIds':[],'sex':0,'remark':'应用中心演示账号，仅用于虚构业务'})
 admin('/system/permission/assign-user-role',{'userId':uid,'roleIds':[rid]});account.update(id=uid,roleId=rid,deptId=dept)
accounts_file.write_text(json.dumps(accounts,ensure_ascii=False,indent=2),'utf8')
statefile=folder/('portal-demo'+suffix+'.json');state=json.loads(statefile.read_text('utf8')) if statefile.exists() else {}
def save():statefile.write_text(json.dumps(state,ensure_ascii=False,indent=2),'utf8')
def register(kind,id,name,description,grants,**publish):
 e=admin('/work/portal/apps',{'kind':kind,'resourceId':id});e=admin('/work/portal/apps/'+e['id'],{'revision':e['revision'],'name':name,'description':description,'accessMode':'INTERNAL','grants':grants},'PUT');e=admin('/work/portal/apps/'+e['id']+'/publish',{'revision':e['revision'],**publish});return e['id']
def grant(subject,id,**rights):return dict(subjectType=subject,subjectId=id,canUse=False,canDesign=False,canData=False,canPublish=False,useMode='WRITE',dataScope='OWN',**{})|rights
grants=[grant('ROLE',accounts['employee']['roleId'],canUse=True),grant('USER',accounts['designer']['id'],canDesign=True),grant('USER',accounts['data']['id'],canData=True,dataScope='ALL')]
if 'app' not in state:
 a=admin('/work/workspace/apps',{'name':'员工服务与费用办理（演示）'});state['app']=a['id'];save()
base='/work/workspace/apps/'+state['app'];model=admin(base+'/model')
if not model['publishedVersion']:
 definition={'entities':[{'key':'requests','name':'服务与费用申请','fields':[{'key':'name','label':'申请事项','type':'text','required':True},{'key':'category','label':'申请类型','type':'select','options':['办公服务','培训费用','出差费用'],'required':True},{'key':'amount','label':'申请金额','type':'number','min':0,'required':True},{'key':'date','label':'申请日期','type':'date','required':True},{'key':'description','label':'说明','type':'textarea','required':True}],'approval':{'enabled':True,'approvers':[accounts['data']['id']],'condition':{'enabled':False}}}],'pages':[]}
 model=admin(base+'/model',{'revision':model['revision'],'definition':definition},'PUT');admin(base+'/model/publish',{'revision':model['revision']})
state['business']=register('BUSINESS',state['app'],'员工服务与费用办理','员工填报 → 负责人审批 → 查看办理结果。数据与页面编辑分别授权。',grants);save()
if 'form' not in state:
 form=admin('/work/forms/apps',{'name':'员工培训需求与材料收集（演示）','description':'填写培训需求并提交相关材料，由负责人审核。所有信息为演示数据。','color':'#246d59','submitLabel':'提交培训需求','successMessage':'已收到你的申请','rules':[{'type':'input','field':'name','title':'姓名','$required':True},{'type':'select','field':'course','title':'培训方向','$required':True,'options':[{'label':'业务技能','value':'business'},{'label':'数据分析','value':'analysis'}]},{'type':'inputNumber','field':'budget','title':'预计费用','$required':True,'props':{'min':0}},{'type':'input','field':'reason','title':'申请说明','$required':True,'props':{'type':'textarea'}}],'flow':{'mode':'approval','approvers':[accounts['data']['id']],'condition':{'enabled':False}},'layout':{'columns':1,'steps':['培训需求']}})
 state['form']=form['id'];save();form=admin('/work/forms/apps/'+form['id']+'/publish',{'revision':form['revision']})
state['collection']=register('FORM',state['form'],'培训需求与资料收集','实名填写、上传证明资料、原生审批与个人进度查询。',grants);save()
candidates=admin('/work/portal/candidates')['items'];native=next((a for a in candidates if a['kind']=='AI' and a['name']=='企业制度与产品助手'),None)
if native:state['knowledge']=register('AI',native['id'],'企业制度与产品助手','检索企业知识，回答制度、材料与办理规范问题。',[grant('ROLE',accounts['employee']['roleId'],canUse=True)])
native=next((a for a in candidates if a['kind']=='AI' and a.get('connector')=='workspace'),None)
if native:state['businessAi']=register('AI',native['id'],'我的业务办理助手','按你的业务权限读取申请记录，解释状态并提示下一步。',[grant('ROLE',accounts['employee']['roleId'],canUse=True)],businessAppId=state['app'])
save();print('Portal demonstrations ready',suffix or 'platform',len(state),'references; credentials saved privately',flush=True)
