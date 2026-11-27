"""Exercise relational data, release compatibility, role boundaries, native approval and research."""
from work_api import Api,ROOT,sql
import json,uuid,time,urllib.request
api=Api();demo=Api('demo');checks=[];prefix='/work/workspace'
def check(name,condition):
    assert condition,name
    checks.append(name);print('PASS',name,flush=True)
def no(path,data=None,method=None,client=demo):return client(path,data,method,raw=True)['code']!=0
field=lambda key,label,kind='text',**kw:{'key':key,'label':label,'type':kind,'required':True,**kw}
definition={'entities':[
 {'key':'customers','name':'客户档案','fields':[field('name','客户名称'),field('industry','所属行业','select',options=['制造业','服务业','其他']),field('contact','联系人')],'approval':{'enabled':False}},
 {'key':'projects','name':'项目台账','fields':[field('name','项目名称'),field('customer','所属客户','reference',targetEntity='customers',targetLabel='name'),field('budget','预算金额','number',min=0),field('status','执行状态','select',options=['筹备中','进行中','已完成'])],'approval':{'enabled':False}},
 {'key':'expenses','name':'费用申请','fields':[field('name','费用事项'),field('project','所属项目','reference',targetEntity='projects',targetLabel='name'),field('amount','申请金额','number',min=0),field('date','发生日期','date'),field('description','费用说明','textarea')],'approval':{'enabled':True,'approvers':[api.user],'condition':{'enabled':True,'field':'amount','operator':'gte','value':'1000'}}}
],'pages':[]}
folder=ROOT/'.runtime/appliance';app=api(prefix+'/apps',{'name':'客户项目与费用协作（演示）'});aid=app['id'];base=prefix+'/apps/'+aid
state=api(base+'/model',{'revision':0,'definition':definition},'PUT');definition=state['definition'];published=api(base+'/model/publish',{'revision':state['revision']})
check('three tables and three generated pages published',len(api(base+'/model/runtime')['definition']['pages'])==3)
check('unassigned member cannot view application',no(base+'/model'))
api(base+'/members/'+str(demo.user),{'role':'EDITOR','rowScope':'ALL'},'PUT')
check('shared app visible to editor',any(a['id']==aid for a in demo(prefix+'/bootstrap')['apps']))
check('editor cannot alter model',no(base+'/model',{'revision':published['revision'],'definition':definition},'PUT'))
def create(entity,values,client=demo):return client(base+'/entities/'+entity+'/rows',values)
customer=create('customers',{'name':'清河精密制造','industry':'制造业','contact':'王经理'})
project=create('projects',{'name':'产线数字化升级','customer':customer['id'],'budget':260000,'status':'进行中'})
check('reference label resolves from stored customer',project['_labels']['customer']=='清河精密制造')
check('foreign record reference rejected',no(base+'/entities/projects/rows',{'name':'非法关联','customer':str(uuid.uuid4()),'budget':1,'status':'进行中'}))
check('referenced customer cannot be deleted',no(base+'/entities/customers/rows/'+customer['id']+'?revision='+str(customer['revision']),method='DELETE'))
check('invalid calendar date rejected',no(base+'/entities/expenses/rows',{'name':'错误日期','project':project['id'],'amount':100,'date':'2026-02-30','description':'测试'}))
expense=create('expenses',{'name':'设备校准与现场调研','project':project['id'],'amount':1800,'date':'2026-11-25','description':'完成生产线设备校准、现状调研与优化建议收集。'})
submitted=demo(base+'/entities/expenses/rows/'+expense['id']+'/submit',{'revision':expense['revision']})
check('submission starts real Flowable instance',submitted['workflow_state']=='PENDING' and submitted.get('process_id'))
check('pending record cannot be changed',no(base+'/entities/expenses/rows/'+expense['id'],{**expense,'amount':2},'PUT'))
inbox=api(prefix+'/inbox');task=next(t for t in inbox if t['id']==expense['id'])
check('non-assignee cannot approve task',no(prefix+'/inbox/'+task['taskId'],{'approve':True,'reason':'越权'}))
api(prefix+'/inbox/'+task['taskId'],{'approve':True,'reason':'已核对费用与项目预算，同意执行。'})
approved=next(r for r in demo(base+'/entities/expenses/rows')['items'] if r['id']==expense['id'])
check('native approval updates application record',approved['workflow_state']=='APPROVED')
second=create('expenses',{'name':'差旅预算复核','project':project['id'],'amount':1200,'date':'2026-11-25','description':'待确认出差明细。'})
demo(base+'/entities/expenses/rows/'+second['id']+'/submit',{'revision':second['revision']});task=next(t for t in api(prefix+'/inbox') if t['id']==second['id']);api(prefix+'/inbox/'+task['taskId'],{'approve':False,'reason':'请补充行程与人员名单。'})
rejected=next(r for r in demo(base+'/entities/expenses/rows')['items'] if r['id']==second['id']);check('native rejection updates record',rejected['workflow_state']=='REJECTED')
small=create('expenses',{'name':'调研资料印制','project':project['id'],'amount':320,'date':'2026-11-25','description':'现场问卷和说明材料印制。'})
check('approval threshold evaluated by server',demo(base+'/entities/expenses/rows/'+small['id']+'/submit',{'revision':small['revision']})['workflow_state']=='APPROVED')
api(base+'/members/'+str(demo.user),{'role':'VIEWER','rowScope':'ALL'},'PUT')
check('viewer can read but cannot write',len(demo(base+'/entities/customers/rows')['items'])>0 and no(base+'/entities/customers/rows',{'name':'越权','industry':'其他','contact':'测试'}))
own=create('customers',{'name':'平台管理员专属客户','industry':'服务业','contact':'李经理'},api)
api(base+'/members/'+str(demo.user),{'role':'EDITOR','rowScope':'OWN'},'PUT')
check('own-row scope excludes other owner',own['id'] not in [r['id'] for r in demo(base+'/entities/customers/rows')['items']])
check('own-row scope cannot reference other owner',no(base+'/entities/projects/rows',{'name':'越权关联','customer':own['id'],'budget':10,'status':'进行中'}))
api(base+'/members/'+str(demo.user),{'role':'EDITOR','rowScope':'ALL'},'PUT')
check('stale record update rejected',no(base+'/entities/projects/rows/'+project['id'],{**project,'revision':0},'PUT'))
bad=json.loads(json.dumps(definition));bad['entities'][0]['fields'].pop();saved=api(base+'/model',{'revision':published['revision'],'definition':bad},'PUT')
check('release cannot remove populated field',no(base+'/model/publish',{'revision':saved['revision']},client=api))
restored=api(base+'/model/restore',{'version':1,'revision':saved['revision']});check('release restore creates editable draft',len(restored['definition']['entities'][0]['fields'])==3)
page=api(base+'/pages/projects?preview=true');newpage=api(base+'/pages/projects',{'revision':restored['revision'],'schema':page['schema']},'PUT');api(base+'/model/publish',{'revision':newpage['revision']})
check('generated AMIS relational page saves and publishes',api(base+'/pages/projects')['schema']['type']=='page')
check('unsafe page URL is rejected',no(base+'/pages/projects',{'revision':newpage['revision']+1,'schema':{'type':'page','api':{'url':'https://example.com'}}},'PUT',api))
count=demo(base+'/entities/customers/rows')['total'];check('batch import rollback is atomic',no(base+'/entities/customers/import',[{'name':'应回滚','industry':'其他','contact':'测试'},{'name':'不完整'}]) and demo(base+'/entities/customers/rows')['total']==count)
boundary='WorkBoundary'+uuid.uuid4().hex
content='''生产线改进调研纪要\n2026年11月内部调研覆盖3条产线、18名一线人员。设备点检记录存在遗漏，现场人员建议统一电子台账并设置每日提醒。\n预算建议：先试点1条产线，预算260000元。经费审批需核对报价和验收计划。\n局限：本材料为内部演示资料，数据不是客户的真实生产数据，不代表行业总体。'''
body=('--'+boundary+'\r\nContent-Disposition: form-data; name="file"; filename="work-research-demo.txt"\r\nContent-Type: text/plain\r\n\r\n'+content+'\r\n--'+boundary+'--\r\n').encode('utf8')
headers={**api.headers,'Content-Type':'multipart/form-data; boundary='+boundary};doc=json.load(urllib.request.urlopen(urllib.request.Request(api.base+base+'/documents',data=body,headers=headers)))
check('local document extracted and stored',doc['code']==0);docid=doc['data']['id'];key=uuid.uuid4().hex;payload={'title':'生产线改进与数字化实施建议','cutoff':'2026-11-25','documents':[docid],'includeAi':False,'requestKey':key}
report=api(base+'/research',payload);check('research request idempotent',api(base+'/research',payload)['id']==report['id'])
for _ in range(40):
 report=api(prefix+'/reports/'+report['id'])
 if report['status'] not in ['QUEUED','RUNNING']:break
 time.sleep(1)
check('local research includes immutable citations',report['status']=='COMPLETED' and report['snapshot']['sources'][0]['sha256'] and report['snapshot']['sources'][0]['excerpts'])
report=api(prefix+'/reports/'+report['id']+'/review',{'action':'REVIEW','text':'建议以一条产线开展数字化试点，预算260000元，先统一电子点检台账。[S1]\n本结论仅依据内部演示材料，仍需核对实际报价。','note':'已核对原文和预算，仅用于演示。','revision':report['review']['revision']},'PUT')
report=api(prefix+'/reports/'+report['id']+'/review',{'action':'ARCHIVE','text':report['result']['interpretation'],'note':'复核通过并归档。','revision':report['review']['revision']},'PUT')
check('review and archive preserve edited report',report['review']['state']=='ARCHIVED' and report['result']['reviewStatus']=='已归档')
check('archived report immutable',no(prefix+'/reports/'+report['id']+'/review',{'action':'SAVE','text':'修改归档','revision':report['review']['revision']},'PUT',api))
for fmt in ['docx','pdf']:
 data=urllib.request.urlopen(urllib.request.Request(api.base+prefix+'/reports/'+report['id']+'/export?format='+fmt,headers=api.headers)).read();(folder/('application-report.'+fmt)).write_bytes(data);check('research '+fmt+' export',data.startswith(b'PK' if fmt=='docx' else b'%PDF'))
api(base+'/members/'+str(demo.user),{'role':'REMOVE','rowScope':'ALL'},'PUT');check('membership revocation takes effect immediately',no(base+'/entities/projects/rows'));api(base+'/members/'+str(demo.user),{'role':'EDITOR','rowScope':'ALL'},'PUT')
result={'appId':aid,'reportId':report['id'],'documentId':docid,'checks':checks};(folder/'application-verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),'utf8');print(json.dumps({'checks':len(checks),'appId':aid},ensure_ascii=False))
