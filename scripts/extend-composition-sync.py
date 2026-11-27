from pathlib import Path
root=Path(__file__).resolve().parents[1];p=root/'deploy/appliance/sync_data.py';t=p.read_text('utf8')
t=t.replace('            read.execute("SELECT * FROM work_export_project_ledger")', '''            for table in ['project_ledger']:
                write.execute("SHOW COLUMNS FROM "+table);columns={r[0] for r in write.fetchall()}
                for column,kind in [('tenant_id','BIGINT'),('app_id','CHAR(36)'),('owner_id','BIGINT')]:
                    if column not in columns:write.execute('ALTER TABLE '+table+' ADD COLUMN '+column+' '+kind)
            read.execute("SELECT * FROM work_export_project_ledger")''')
t=t.replace('            read.execute("SELECT * FROM work_export_business_records")', '''            write.execute('SHOW COLUMNS FROM business_records');columns={r[0] for r in write.fetchall()}
            for column,kind in [('tenant_id','BIGINT'),('app_id','CHAR(36)'),('owner_id','BIGINT')]:
                if column not in columns:write.execute('ALTER TABLE business_records ADD COLUMN '+column+' '+kind)
            read.execute("SELECT * FROM work_export_business_records")''')
t=t.replace('INSERT INTO business_records VALUES (%s,%s,%s,%s,%s,%s,%s,%s)','INSERT INTO business_records(id,application_name,entity_key,record_name,amount,workflow_state,created_at,synced_at,tenant_id,app_id,owner_id) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)').replace("record['created_at'],stamp))","record['created_at'],stamp,record['tenant_id'],record['app_id'],record['owner_id']))")
t=t.replace('INSERT INTO project_ledger VALUES (%s,%s,%s,%s,%s,%s,%s,%s)','INSERT INTO project_ledger(id,application_name,name,department,status,budget,spent,synced_at,tenant_id,app_id,owner_id) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)').replace("data.get('spent',0),stamp))","data.get('spent',0),stamp,p['tenant_id'],p['app_id'],p['owner_id']))")
t=t.replace('            destination.commit()','            from sync_composition import synchronize as sync_composition\n            sync_composition(read,write,stamp)\n            destination.commit()');p.write_text(t,'utf8')
p=root/'deploy/compose.appliance.yaml';t=p.read_text('utf8').replace('- ./appliance/sync_data.py:/work/sync_data.py:ro','- ./appliance:/work:ro');p.write_text(t,'utf8')
p=root/'scripts/install-appliance.py';t=p.read_text('utf8').replace("mount(RELEASE/'appliance/configuration/sync_data.py','/work/sync_data.py:ro')","mount(RELEASE/'appliance/configuration','/work:ro')");t=t.replace(' return cmd\n',' import importlib.util\n spec=importlib.util.spec_from_file_location("composition_views",RELEASE/"appliance/configuration/composition_views.py");module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);lifecycle.sql(cmd,module.views(tenant,source))\n return cmd\n',1);p.write_text(t,'utf8')
import sys
sys.path.insert(0,str(root/'deploy/appliance'));from composition_views import views
from work_api import sql
platform=dict(line.split('=',1) for line in (root/'deploy/.env').read_text('utf8').splitlines() if '=' in line and not line.startswith('#'));sql(views(1,platform.get('MYSQL_DATABASE','work_workbench')))
print('Tenant-scoped analysis export definitions prepared')
