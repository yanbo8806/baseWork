"""Continue new business setup after browser publishes the version; all records are fictional."""
import json,uuid,copy,urllib.request,time
from work_api import ROOT,Api
from composition_api import client
admin,suffix=client();folder=ROOT/'.runtime/appliance';file=folder/('canvas-demo'+suffix+'.json');state=json.loads(file.read_text('utf8'));accounts=json.loads((folder/('canvas-accounts'+suffix+'.json')).read_text('utf8'))
def save():file.write_text(json.dumps(state,ensure_ascii=False,indent=2),'utf8')
def login(role):
 a=Api.__new__(Api);a.base=admin.base;a.headers={'Content-Type':'application/json','tenant-id':admin.headers['tenant-id']};r=a('/system/auth/login',{k:accounts[role][k] for k in ['username','password']});a.user=r['userId'];a.headers['Authorization']='Bearer '+r['accessToken'];return a
a=login('designer');base='/work/workspace/apps/'+state['app'];assert a(base+'/model')['publishedVersion']>0
if not a(base+'/entities/employees/rows')['items']:
 for row in [{'employee_no':'RD001','name':'林晓（演示）','department':'研发部','grade':'P3','years':3,'score':92,'hours':32,'certificate':'有效'},{'employee_no':'OP002','name':'陈宇（演示）','department':'运营部','grade':'P3','years':1,'score':78,'hours':12,'certificate':'待补充'},{'employee_no':'RD003','name':'周宁（演示）','department':'研发部','grade':'P4','years':4,'score':90,'hours':40,'certificate':'有效'}]:a(base+'/entities/employees/rows',row)
if not a(base+'/entities/funds/rows')['items']:
 for code,amount,party in [('F001',2400,'本地培训中心'),('F002',1250.30,'资料服务商'),('F003',500,'调研协作单位')]:a(base+'/entities/funds/rows',{'code':code,'amount':amount,'date':'2026-11-26','party':party})
if 'form' not in state:
 rules=[{'field':'employee_no','title':'工号','type':'input','$required':True},{'field':'name','title':'姓名','type':'input','$required':True},{'field':'current_grade','title':'当前职级','type':'select','$required':True,'options':[{'label':v,'value':v} for v in ['P3','P4']]},{'field':'target_grade','title':'申请职级','type':'radio','$required':True,'options':[{'label':v,'value':v} for v in ['P4','P5']]}]
 for key,title in [('years','任职年限'),('score','绩效分数'),('hours','培训学时')]:rules.append({'field':key,'title':title,'type':'inputNumber','$required':True,'props':{'min':0,'max':100,'precision':0}})
 rules.extend([{'field':'certificate','title':'岗位证书','type':'select','$required':True,'options':[{'label':v,'value':v} for v in ['有效','待补充']]},{'field':'topics','title':'期望培训方向','type':'checkbox','options':[{'label':v,'value':v} for v in ['数据分析','业务管理','专业技能']]},{'field':'expected_date','title':'期望培训日期','type':'datePicker'},{'field':'satisfaction','title':'现有培训满意度','type':'rate','props':{'max':5}},{'field':'urgent','title':'需要加急','type':'switch'},{'field':'reason','title':'加急说明','type':'input','$required':True,'props':{'type':'textarea'}},{'field':'notes','title':'补充说明','type':'input','props':{'type':'textarea'}}])
 schema={'name':'岗位晋升与培训资料收集','description':'提交岗位资格与培训需求，系统将核对资料、生成建议并交由负责人审核。演示人员均为虚构。','color':'#216f58','submitLabel':'提交资格与培训申请','successMessage':'申请已提交，请在我的申请中查看办理进度。','rules':rules,'flow':{'mode':'collect','approvers':[]},'layout':{'columns':2,'steps':['岗位资格','培训与证明']},'fieldConfig':{**{r['field']:{'step':0 if i<8 else 1} for i,r in enumerate(rules)},'reason':{'step':1,'visibleWhen':{'enabled':True,'field':'urgent','operator':'eq','value':'true'}},'notes':{'step':1,'wide':True}}}
 form=a('/work/forms/apps',schema);state['form']=form['id'];save()
 form=a('/work/forms/apps/'+form['id']+'/publish',{'revision':form['revision']})
 # The design UI will also edit and republish this form.
 e=a('/work/portal/apps',{'kind':'FORM','resourceId':state['form']});state['formEntry']=e['id'];save()
 e=a('/work/portal/apps/'+e['id'],{'revision':e['revision'],'name':'岗位晋升与培训资料收集','description':'实名填报、资料上传、资格核对、人工审批和报告。','accessMode':'INTERNAL','grants':state['grants']},'PUT');a('/work/portal/apps/'+e['id']+'/publish',{'revision':e['revision']})
sources=a(base+'/sources')
def source(name,kind,definition):
 old=next((x for x in sources if x['name']==name),None);return old['id'] if old else a(base+'/sources',{'name':name,'kind':kind,'definition':definition})['id']
state['employeeSource']=source('人员档案','WORKSPACE',{'appId':state['app'],'entity':'employees'});state['fundSource']=source('资金台账','WORKSPACE',{'appId':state['app'],'entity':'funds'});state['formSource']=source('资格与培训收集','FORM',{'formId':state['form']})
datasets=a(base+'/datasets')
for key,name,src,group,sumfield in [('gradeDataset','人员职级统计',state['employeeSource'],'grade',''),('fundDataset','经费构成统计',state['fundSource'],'party','amount')]:
 old=next((d for d in datasets if d['name']==name),None);state[key]=old['id'] if old else a(base+'/datasets',{'name':name,'definition':{'sourceId':src,'groupBy':group,'sumField':sumfield},'publishBi':True})['id']
knowledge=a(base+'/knowledge');state['knowledgeId']=next(k['id'] for k in knowledge if '核对与报告' in k['name']);save()
if 'flow' not in state:
 fields=['employee_no','name','current_grade','target_grade','years','score','hours','certificate'];steps=[{'type':'IMPORT','sourceId':state['formSource'],'entity':'promotions','mapping':[{'target':k,'source':k} for k in fields]},{'type':'CHECK','kind':'PROMOTION','title':'岗位晋升资格核对','config':{'leftKey':'employee_no','rules':[{'field':'years','label':'任职年限','operator':'gte','value':2},{'field':'score','label':'绩效分数','operator':'gte','value':85},{'field':'hours','label':'培训学时','operator':'gte','value':24},{'field':'certificate','label':'岗位证书','operator':'eq','value':'有效'}]}},{'type':'AI','message':'结合企业规范解释资格核对结果，说明证据与待人工确认事项，简要作答。'},{'type':'APPROVAL','approvers':[accounts['reviewer']['id']]},{'type':'UPDATE','entity':'employees','matchField':'employee_no','inputField':'employee_no','expectedField':'grade','expectedInputField':'current_grade','mapping':[{'target':'grade','source':'target_grade'}]},{'type':'DATASET','datasetId':state['gradeDataset']},{'type':'REPORT','title':'人才发展评审与培训调研报告','documents':[],'knowledgeIds':[state['knowledgeId']],'datasetIds':[state['gradeDataset']],'chapters':['申请与资格依据','人工审批和档案变更','培训建议与后续安排'],'requirements':'正式中文报告，注明虚构演示，引用现有证据，区分事实和建议。','includeAi':True}]
 state['flow']=a(base+'/flows',{'name':'资格收集到评审报告','enabled':True,'definition':{'trigger':{'type':'FORM_SUBMITTED','sourceId':state['formSource']},'steps':steps}})['id'];save()
if 'document' not in state:
 content='人才发展调研访谈纪要（虚构演示）\n研发部建议加强数据分析培训，运营部建议强化跨部门协作。首批计划三名员工，培训预算2400元。岗位晋升须结合任职年限、绩效、培训证明与岗位证书，由负责人审核，AI仅提供参考。资料来源为本次内部访谈，不代表行业总体。'
 boundary='work'+uuid.uuid4().hex;body=('--'+boundary+'\r\nContent-Disposition: form-data; name="file"; filename="talent-interview.md"\r\nContent-Type: text/plain\r\n\r\n'+content+'\r\n--'+boundary+'--\r\n').encode();r=json.load(urllib.request.urlopen(urllib.request.Request(a.base+base+'/documents',headers={**a.headers,'Content-Type':'multipart/form-data; boundary='+boundary},data=body)));assert r['code']==0;state['document']=r['data']['id'];save()
print('New business sources, datasets, real approval flow, knowledge and document ready')
