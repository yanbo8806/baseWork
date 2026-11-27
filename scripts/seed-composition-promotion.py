"""Idempotent fictional promotion workflow connecting collection, records, checks, AI, BPM, BI and reports."""
import json,uuid,urllib.request,urllib.error
from work_api import Api,ROOT
from composition_api import client
api,edition=client();name='职级晋升与人才评审（组合演示）';apps=api('/work/workspace/bootstrap')['apps'];app=next((a for a in apps if a['name']==name),None) or api('/work/workspace/apps',{'name':name});aid=app['id'];base='/work/workspace/apps/'+aid
f=lambda key,label,type='text',**more:{'key':key,'label':label,'type':type,'required':True,**more}
employee=[f('employee_no','工号'),f('name','姓名'),f('department','部门'),f('grade','当前职级','select',options=['P3','P4','P5']),f('years','任职年限','number'),f('score','年度绩效','number'),f('hours','培训学时','number'),f('certificate','岗位证书')]
application=[f('employee_no','工号'),f('name','姓名'),f('current_grade','申请时职级'),f('target_grade','申请职级'),f('years','任职年限','number'),f('score','年度绩效','number'),f('hours','培训学时','number'),f('certificate','岗位证书')]
model=api(base+'/model')
if not model['publishedVersion']:
 definition={'entities':[{'key':'employees','name':'人员档案','fields':employee,'approval':{'enabled':False}},{'key':'applications','name':'晋升申请','fields':application,'approval':{'enabled':False}}],'pages':[]};model=api(base+'/model',{'revision':model['revision'],'definition':definition},'PUT');api(base+'/model/publish',{'revision':model['revision']})
rows=api(base+'/entities/employees/rows')['items']
for number,person,score,years,hours in [('EMP001','张晨（演示）',92,3,32),('EMP002','李宁（演示）',72,1,12),('EMP003','王悦（演示）',90,3,32),('EMP004','周阳（演示）',91,3,32)]:
 if not any(r['employee_no']==number for r in rows):api(base+'/entities/employees/rows',{'employee_no':number,'name':person,'department':'研发部','grade':'P3','years':years,'score':score,'hours':hours,'certificate':'有效'})
forms=api('/work/forms/apps');form=next((x for x in forms if x['name']=='职级晋升申请与证明材料（演示）'),None)
if not form:
 rules=[]
 for field in application:
  rule={'field':field['key'],'title':field['label'],'type':'inputNumber' if field['type']=='number' else 'input','$required':True}
  if field['type']=='number':rule['props']={'min':0,'max':1000,'precision':2}
  rules.append(rule)
 form=api('/work/forms/apps',{'name':'职级晋升申请与证明材料（演示）','description':'虚构演示：填写后自动建立申请，进行资格核对、AI解释和人工评审。批准后更新人员档案并形成报告。请上传绩效、培训或证书资料。','color':'#236758','submitLabel':'提交晋升申请','successMessage':'申请已接收，后续进入资格核对与人工评审。','flow':{'mode':'collect','approvers':[]},'rules':rules})
if not form['publishedVersion']:form=api('/work/forms/apps/'+form['id']+'/publish',{'revision':form['revision']})
current=api(base+'/sources')
def source(name,kind,definition):
 old=next((x for x in current if x['name']==name),None)
 return old['id'] if old else api(base+'/sources',{'name':name,'kind':kind,'definition':definition})['id']
form_source=source('晋升收集资料','FORM',{'formId':form['id']});employee_source=source('人员档案数据','WORKSPACE',{'appId':aid,'entity':'employees'});application_source=source('晋升申请数据','WORKSPACE',{'appId':aid,'entity':'applications'})
datasets=api(base+'/datasets');dataset=next((x for x in datasets if x['name']=='人员职级分布'),None)
dataset_id=dataset['id'] if dataset else api(base+'/datasets',{'name':'人员职级分布','definition':{'sourceId':employee_source,'groupBy':'grade','sumField':''},'publishBi':True})['id']
knowledge=api(base+'/knowledge');kid=next(k['id'] for k in knowledge if '核对与报告' in k['name']);mapping=[{'target':field['key'],'source':field['key']} for field in application]
steps=[{'type':'IMPORT','sourceId':form_source,'entity':'applications','mapping':mapping},
 {'type':'CHECK','kind':'PROMOTION','title':'晋升资格与证据核对','config':{'leftKey':'employee_no','rules':[{'field':'years','label':'任职年限','operator':'gte','value':2},{'field':'score','label':'年度绩效','operator':'gte','value':85},{'field':'hours','label':'培训学时','operator':'gte','value':24},{'field':'certificate','label':'岗位证书','operator':'eq','value':'有效'}]}},
 {'type':'AI','message':'根据职级晋升核对快照与企业规范解释资格初核结果，逐项提示差异与补证。最终决定由人工评审。'},
 {'type':'APPROVAL','approvers':[api.user]},
 {'type':'UPDATE','entity':'employees','matchField':'employee_no','inputField':'employee_no','expectedField':'grade','expectedInputField':'current_grade','mapping':[{'target':'grade','source':'target_grade'}]},
 {'type':'DATASET','datasetId':dataset_id},
 {'type':'REPORT','title':'职级晋升评审与档案更新报告（演示）','documents':[],'knowledgeIds':[kid],'datasetIds':[dataset_id],'chapters':['申请与资格依据','人工评审与档案更新','后续建议与资料局限'],'requirements':'明确虚构演示。依据审批快照、原始证明和档案变更写作，引用已有来源；不得将AI建议当作审批。','includeAi':True}]
flows=api(base+'/flows');flow=next((x for x in flows if x['name']=='晋升申请到档案更新'),None)
if not flow:flow=api(base+'/flows',{'name':'晋升申请到档案更新','enabled':True,'definition':{'trigger':{'type':'FORM_SUBMITTED','sourceId':form_source},'steps':steps}})
manifest={'appId':aid,'formId':form['id'],'publicPath':form['publicPath'],'flowId':flow['id'],'sourceId':form_source,'employeeSourceId':employee_source,'datasetId':dataset_id,'knowledgeId':kid,'steps':steps};(ROOT/('.runtime/appliance/composition-demo'+edition+'.json')).write_text(json.dumps(manifest,ensure_ascii=False,indent=2),'utf8');print('Promotion composition demo configured',aid,flush=True)
