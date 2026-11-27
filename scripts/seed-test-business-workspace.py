"""Create idempotent fictional business checks and validate real AI/report workflows."""
import json,uuid,time,urllib.request,urllib.error,datetime,os
from work_api import ROOT,Api
api=Api();app='8fe12b2d-f2a2-4665-aae1-2f4492b85a1d';base='/work/workspace/apps/'+app;results=[]
def check(name,condition):
 assert condition,name
 results.append(name);print('PASS',name,flush=True)
cases=[('PROMOTION','职级晋升资格核对（演示）',{'left':[{'id':'P001','name':'张晨（演示）','years':'3','score':'92','hours':'32','certificate':'有效'},{'id':'P002','name':'李宁（演示）','years':'1.5','score':'82','hours':'24','certificate':'有效'},{'id':'P003','name':'王悦（演示）','years':'2','score':'88','certificate':'待补充'}],'right':[],'config':{'leftKey':'id','rules':[{'field':'years','label':'现职级任职年限','operator':'gte','value':2},{'field':'score','label':'年度绩效','operator':'gte','value':85},{'field':'hours','label':'培训学时','operator':'gte','value':24},{'field':'certificate','label':'岗位证书','operator':'eq','value':'有效'}]}}),('DATA','人员档案双表核对（演示）',{'left':[{'id':'D001','name':'张晨','department':'财务部'},{'id':'D002','name':'李宁','department':'运营部'},{'id':'D003','name':'王悦','department':'研发部'}],'right':[{'id':'D001','name':'张晨','department':'财务部'},{'id':'D002','name':'李宁','department':'销售部'},{'id':'D004','name':'周阳','department':'研发部'}],'config':{'leftKey':'id','rightKey':'id','fields':[{'left':'name','right':'name','label':'姓名','type':'text'},{'left':'department','right':'department','label':'部门','type':'text'}]}}),('FUNDS','11月资金台账与流水核对（演示）',{'left':[{'id':'F001','amount':'1250.30','date':'2026-11-20','party':'清河供应商'},{'id':'F002','amount':'8000.00','date':'2026-11-21','party':'东方设备'},{'id':'F003','amount':'500','date':'2026-11-22','party':'运维服务'},{'id':'F004','amount':'99','date':'2026-11-22','party':'重复示例'},{'id':'F004','amount':'99','date':'2026-11-22','party':'重复示例'}],'right':[{'id':'F001','amount':'1250.3','date':'2026-11-20','party':'清河供应商'},{'id':'F002','amount':'7800','date':'2026-11-21','party':'东方设备'},{'id':'F005','amount':'600','date':'2026-11-22','party':'待认领入账'}],'config':{'leftKey':'id','rightKey':'id','tolerance':0,'fields':[{'left':'amount','right':'amount','label':'交易金额','type':'amount'},{'left':'date','right':'date','label':'交易日期','type':'text'},{'left':'party','right':'party','label':'交易对手','type':'text'}]}})]
existing=api(base+'/checks');ids={}
for kind,title,payload in cases:
 old=next((c for c in existing if c['title']==title),None)
 result=api(base+'/checks/'+old['id']) if old else api(base+'/checks',{'kind':kind,'title':title,**payload})
 ids[kind]=result['id'];check(kind+' contains actual comparison details',bool(result['result']['details']) and result['result']['counts']['MATCH']==1)
 if kind=='FUNDS':check('Decimal amount difference is exactly 200',any('200.00' in d['reason'] for d in result['result']['details']));check('Duplicate transaction is never auto-matched',result['result']['counts']['DUPLICATE']==1)
kb=api(base+'/knowledge');check('Native knowledge catalog available',len(kb)>=2)
shared=next(k['id'] for k in kb if '核对与报告' in k['name'])
documents=[('11月资金核对访谈纪要（演示）.md','本资料为虚构演示。财务访谈记录：F002台账8000元，银行实际付款7800元，存在200元差额，原因待财务核实。F003台账500元未在所选流水发现；F005流水600元待认领。F004单据编号重复，应确认后再处理，不得自行冲销。'),('资金管理流程改进调研（演示）.md','本资料为虚构演示。调研发现台账和流水采用人工录入，匹配键是单据编号。建议双人复核重复单号，建立差异处理记录并补齐附件。未经财务核实不得将差额认定为手续费、退款或损失。报告须说明数据范围和局限。')]
current=api(base+'/documents');document_ids=[]
for name,body in documents:
 old=next((d for d in current if d['title']==name),None)
 if old:document_ids.append(old['id']);continue
 boundary='work'+uuid.uuid4().hex;payload=('--'+boundary+'\r\nContent-Disposition: form-data; name="file"; filename="'+name+'"\r\nContent-Type: text/plain\r\n\r\n'+body+'\r\n--'+boundary+'--\r\n').encode()
 req=urllib.request.Request(api.base+base+'/documents',data=payload,headers={**api.headers,'Content-Type':'multipart/form-data; boundary='+boundary})
 r=json.load(urllib.request.urlopen(req));check('Fictional source uploaded',r['code']==0);document_ids.append(r['data']['id'])
run=api(base+'/ai-runs?checkId='+ids['FUNDS'],{'message':'请根据资金核对快照解释差额、未达账项和重复单号，结合企业规范给出补证与人工复核步骤。不要推测差异原因。','requestKey':'workspace_test_'+uuid.uuid4().hex})
report=api(base+'/research',{'title':'11月资金核对与流程改进调研报告（演示）','cutoff':datetime.date.today().isoformat(),'documents':document_ids,'knowledgeIds':[shared],'checkId':ids['FUNDS'],'requirements':'按正式调研报告规范撰写，事实标明来源；列出200元差额且不得猜测原因；所有虚构演示数据必须明确标识。','chapters':['核对范围与资料依据','差异与待补证事项','流程改进与复核建议'],'includeAi':True,'requestKey':'research_demo_'+uuid.uuid4().hex},timeout=120)
check('Report snapshots documents, knowledge, business evidence',{'KNOWLEDGE','BUSINESS_CHECK'}.issubset({s.get('type') for s in report['snapshot']['sources']}) and len(report['snapshot']['sources'])>=4)
state={'checks':results,'appId':app,'checkIds':ids,'runId':run['id'],'reportId':report['id'],'documentIds':document_ids,'knowledgeId':shared};(ROOT/'.runtime/appliance/business-workspace-evidence.json').write_text(json.dumps(state,ensure_ascii=False,indent=2),'utf8')
print('AI and report queued; poll persisted IDs for completion.',flush=True)
