import json,time,importlib.util
from work_api import ROOT,Api
from composition_api import client
admin,suffix=client();folder=ROOT/'.runtime/appliance';accounts=json.loads((folder/('canvas-accounts'+suffix+'.json')).read_text('utf8'));state=json.loads((folder/('canvas-demo'+suffix+'.json')).read_text('utf8'))
spec=importlib.util.spec_from_file_location('native',ROOT/'scripts/canvas-tools-api.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
def login(role):
 a=Api.__new__(Api);a.base=admin.base;a.headers={'Content-Type':'application/json','tenant-id':admin.headers['tenant-id']};r=a('/system/auth/login',{k:accounts[role][k] for k in ['username','password']});a.user=r['userId'];a.headers['Authorization']='Bearer '+r['accessToken'];return a
dev=login('designer');native=m.Native(dev);g=native.gql;g('mutation {openSession(defaultLocale:"zh") {locale}}')
connections=g('{userConnections {id name}}')['userConnections'];assert 'work-development' in [x['id'] for x in connections]
g('mutation {initConnection(projectId:"g_GlobalConfiguration",id:"work-development") {id}}');ctx=g('mutation {sqlContextCreate(projectId:"g_GlobalConfiguration",connectionId:"work-development",defaultCatalog:"work_development") {id}}')['sqlContextCreate']['id']
def execute(sql):
 task=g('mutation {asyncSqlExecuteQuery(projectId:"g_GlobalConfiguration",connectionId:"work-development",contextId:'+json.dumps(ctx)+',sql:'+json.dumps(sql)+') {id running error {message}}}')['asyncSqlExecuteQuery']
 for i in range(20):
  task=g('mutation {asyncTaskInfo(id:'+json.dumps(task['id'])+',removeOnFinish:false) {id running error {message} taskResult}}')['asyncTaskInfo']
  if not task['running']:break
  time.sleep(.25)
 assert not task.get('error'),task.get('error');return task
execute('CREATE TABLE IF NOT EXISTS canvas_training_evidence (id VARCHAR(30) PRIMARY KEY, tenant_id BIGINT NOT NULL, owner_id BIGINT NOT NULL, employee_no VARCHAR(30), course VARCHAR(120), hours INT, certificate VARCHAR(40))')
tenant=int(admin.headers['tenant-id'])
execute("INSERT INTO canvas_training_evidence VALUES ('RD001',"+str(tenant)+','+str(dev.user)+",'RD001','数据分析实务',32,'有效'),('OP002',"+str(tenant)+','+str(dev.user)+",'OP002','协作与沟通',12,'待补充') ON DUPLICATE KEY UPDATE hours=VALUES(hours)")
execute("UPDATE canvas_training_evidence SET hours=34 WHERE id='RD001'")
execute("SELECT employee_no,course,hours,certificate FROM canvas_training_evidence ORDER BY employee_no")
execute("UPDATE canvas_training_evidence SET hours=32 WHERE id='RD001'")
g('mutation {sqlContextDestroy(projectId:"g_GlobalConfiguration",connectionId:"work-development",contextId:'+json.dumps(ctx)+')}')
base='/work/workspace/apps/'+state['app'];sources=admin(base+'/sources');old=next((s for s in sources if s['name']=='培训证明数据库'),None)
state['databaseSource']=old['id'] if old else admin(base+'/sources',{'name':'培训证明数据库','kind':'DATABASE','definition':{'table':'canvas_training_evidence','key':'id','fields':['employee_no','course','hours','certificate'],'tenantField':'tenant_id','ownerField':'owner_id'}})['id']
data=dev(base+'/sources/'+state['databaseSource']+'/preview');assert data['total']==2 and any(i['hours']==32 for i in data['items'])
readonly=m.Native(login('reviewer'));readonly.gql('mutation {openSession(defaultLocale:"zh") {locale}}');assert 'work-development' not in [c['id'] for c in readonly.gql('{userConnections {id}}')['userConnections']]
(folder/('canvas-demo'+suffix+'.json')).write_text(json.dumps(state,ensure_ascii=False,indent=2),'utf8');checks=['Developer creates a project table through the native database API','Native SQL inserts updates and queries persisted records','Same project table feeds an authorized business source','Reviewer has no writable development connection'];(folder/('canvas-database'+suffix+'.json')).write_text(json.dumps({'checks':checks},ensure_ascii=False,indent=2),'utf8');print('PASS',checks)
