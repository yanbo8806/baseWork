import json,uuid,http.cookiejar,urllib.request,urllib.error,time,subprocess
from work_api import ROOT,Api
a=Api();demo=Api('demo');m=json.loads((ROOT/'.runtime/appliance/composition-demo.json').read_text('utf8'));base='/work/workspace/apps/'+m['appId'];checks=[]
def check(n,v=True):assert v,n;checks.append(n);print('PASS',n,flush=True)
old=next((g for g in a('/work/workspace/tool-grants') if g['userId']==demo.user),None)
def tools(api):
 opener=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()));opener.open(urllib.request.Request(api.base+'/work/workspace/tool-session',headers=api.headers,data=b'{}')).read()
 def get(path,data=None,headers=None):return json.load(opener.open(urllib.request.Request(api.base.removesuffix('/admin-api')+path,headers=headers or {'Content-Type':'application/json'},data=None if data is None else json.dumps(data).encode()),timeout=90))
 return get
try:
 a('/work/workspace/tool-grants/'+str(demo.user),{'biRole':'AUTHOR','databaseRole':'ANALYST'},'PUT');get=tools(demo)
 gql=lambda query:get('/workspace/database/api/gql',{'query':query})
 gql('mutation {openSession(defaultLocale:"zh") {locale}}');connections=gql('{userConnections {id name}}')['data']['userConnections'];check('Database analyst cannot access raw business snapshot connection',all(c['id']!='work-projects' for c in connections));check('Database analyst retains read-only project SQL',any(c['id']=='work-development-read' for c in connections))
 a('/work/workspace/tool-grants/'+str(demo.user),{'biRole':'AUTHOR','databaseRole':'DEVELOPER'},'PUT');get=tools(demo);gql('mutation {openSession(defaultLocale:"zh") {locale}}');connections=gql('{userConnections {id name}}')['data']['userConnections'];check('Developer retains isolated writable database without snapshot bypass',{'work-development','work-development-read'}.issubset({c['id'] for c in connections}) and all(c['id']!='work-projects' for c in connections))
finally:a('/work/workspace/tool-grants/'+str(demo.user),{'biRole':old['biRole'] if old else 'NONE','databaseRole':old['databaseRole'] if old else 'NONE'},'PUT')
# Newly created definition must show up without any explicit seeding call.
dataset=a(base+'/datasets',{'name':'自动发布验证 '+uuid.uuid4().hex[:6],'definition':{'sourceId':m['employeeSourceId'],'groupBy':'department','sumField':''},'publishBi':True})['id'];get=tools(a);end=time.monotonic()+100;found=False
while time.monotonic()<end:
 names=[x['table_name'] for x in get('/workspace/bi/api/v1/dataset/?q=(page_size:100)')['result']]
 if 'work_dataset_'+dataset.replace('-','') in names:found=True;break
 time.sleep(3)
check('Published dataset appears automatically in native BI',found)
source=next(s for s in a(base+'/sources') if s['kind']=='DATABASE');c=a(base+'/checks',{'title':'数据库与档案培训学时核对（联动验证）','kind':'DATA','leftSourceId':m['employeeSourceId'],'rightSourceId':source['id'],'config':{'leftKey':'employee_no','rightKey':'employee_no','fields':[{'left':'hours','right':'hours','type':'amount','label':'培训学时'}],'tolerance':0}});check('Business checks read shared database and application sources',c['result']['counts']['MATCH']==2)
r=a(base+'/research',{'title':'授权数据集研究快照验证','cutoff':time.strftime('%Y-%m-%d'),'documents':[],'knowledgeIds':[],'sourceIds':[source['id']],'datasetIds':[dataset],'chapters':['依据与统计'],'includeAi':False,'requestKey':'sources_'+uuid.uuid4().hex});check('Report snapshots both registered source and reusable dataset',{'DATA_SOURCE','DATASET'}.issubset({s.get('type') for s in r['snapshot']['sources']}))
(ROOT/'.runtime/appliance/composition-shared-services.json').write_text(json.dumps({'checks':checks,'datasetId':dataset,'reportId':r['id']},ensure_ascii=False,indent=2),'utf8')
