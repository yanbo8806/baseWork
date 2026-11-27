"""Exercise government DDL and tenant/product foreign keys in a temporary MySQL schema."""
import uuid
import json
from pathlib import Path
from work_api import sql
ROOT=Path(__file__).resolve().parents[1]
name='qa_government_'+uuid.uuid4().hex
tick=chr(96)
def run(statement):return sql('USE '+tick+name+tick+';\n'+statement)
sql('CREATE DATABASE '+tick+name+tick+' CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci')
try:
 run('CREATE TABLE system_menu LIKE work_workbench.system_menu; CREATE TABLE system_tenant_package(id BIGINT,menu_ids JSON); INSERT INTO system_tenant_package VALUES(99,JSON_ARRAY(971000,971001,971008));')
 for migration in ['64-independent-screen-instances.sql','68-screen-relational-data.sql','69-safety-screen-products.sql','70-government-screen-product.sql']:
  run((ROOT/'deploy/mysql'/migration).read_text('utf8'))
 assert run('SELECT menu_ids FROM system_tenant_package WHERE id=99').strip()=='[971000, 971001, 971008]'
 assert run('SELECT COUNT(*) FROM system_menu WHERE id=971010').strip()=='1'
 assert run("SELECT COUNT(*) FROM information_schema.tables WHERE table_schema=DATABASE() AND table_name LIKE 'work_screen_gov_%'").strip()=='6'
 assert run('SELECT COUNT(*) FROM work_screen_instance').strip()=='0'
 run("INSERT INTO work_screen_instance(id,tenant_id,owner_user_id,product,name,data_kind,payload,revision) VALUES('00000000-0000-0000-0000-000000000001',7,8,'government-v1','qa','demo','{}',1); INSERT INTO work_screen_dataset(tenant_id,product,instance_id,schema_code,title,subtitle,data_label,data_updated_at) VALUES(7,'government-v1','00000000-0000-0000-0000-000000000001','work.government-screen.v1','qa','qa','qa','2026-01-01T00:00:00Z');")
 run("INSERT INTO work_screen_gov_district VALUES(7,'government-v1','00000000-0000-0000-0000-000000000001',1,'qindu','秦都区',0,NULL,50,50)")
 assert run('SELECT case_count, growth_rate IS NULL FROM work_screen_gov_district').strip()=='0\t1'
 try:
  run("INSERT INTO work_screen_gov_district VALUES(8,'government-v1','00000000-0000-0000-0000-000000000001',1,'qindu','秦都区',0,NULL,50,50)")
  raise AssertionError('Foreign tenant unexpectedly accepted')
 except RuntimeError:pass
 out=ROOT/'.runtime/government-screen/qa';out.mkdir(parents=True,exist_ok=True)
 (out/'migration.json').write_text(json.dumps({'tables':6,'productNode':971010,'customerGrantsPreserved':True,'noAutomaticDemo':True,'foreignTenantFkRejected':True,'nullAndZeroPreserved':True}), 'utf8')
 print('PASS government DDL, scoped foreign keys, NULL/0, no expanded packages or copied customer data')
finally:
 assert name.startswith('qa_government_') and len(name)==46
 sql('DROP DATABASE '+tick+name+tick)
