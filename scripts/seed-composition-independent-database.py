import json,subprocess,sys
from composition_api import client
from work_api import ROOT
sys.argv.append('--standalone') if '--standalone' not in sys.argv else None
api,edition=client();folder=ROOT/'.runtime/appliance/isolated-install-20261125';state=json.loads((folder/'installation.json').read_text('utf8'));m=json.loads((ROOT/('.runtime/appliance/composition-demo'+edition+'.json')).read_text('utf8'));tenant=int(state['tenantId']);owner=int(api.user)
sql="CREATE TABLE IF NOT EXISTS work_development.training_evidence(id VARCHAR(50) PRIMARY KEY,tenant_id BIGINT NOT NULL,owner_id BIGINT NOT NULL,employee_no VARCHAR(50),course VARCHAR(100),hours DECIMAL(10,2),certificate VARCHAR(30));INSERT IGNORE INTO work_development.training_evidence VALUES('TRAIN-DEMO-001',"+str(tenant)+','+str(owner)+",'EMP001','岗位培训（虚构演示）',32,'有效'),('TRAIN-DEMO-002',"+str(tenant)+','+str(owner)+",'EMP002','岗位培训（虚构演示）',12,'有效');"
subprocess.run(['docker','exec','-i','work-private-97ee9f182f94-project-db-1','sh','-c','MYSQL_PWD="$MYSQL_ROOT_PASSWORD" mysql -uroot --default-character-set=utf8mb4'],input=sql.encode(),check=True,capture_output=True)
base='/work/workspace/apps/'+m['appId'];source=next((s for s in api(base+'/sources') if s['name']=='培训证明数据库'),None)
if not source:source=api(base+'/sources',{'name':'培训证明数据库','kind':'DATABASE','definition':{'table':'training_evidence','key':'id','fields':['employee_no','course','hours','certificate'],'tenantField':'tenant_id','ownerField':'owner_id'}})
rows=api(base+'/sources/'+source['id']+'/preview');assert rows['total']==2;print('Independent database source connected with own tenant and user binding')
