"""Verify safety DDL, product scoping and grant preservation in a throwaway MySQL schema."""
import uuid
import json
from pathlib import Path
from work_api import sql
ROOT=Path(__file__).resolve().parents[1]
name='qa_safety_'+uuid.uuid4().hex
tick=chr(96)
def run(statement): return sql('USE '+tick+name+tick+';\n'+statement)
sql('CREATE DATABASE '+tick+name+tick+' CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci')
try:
 run('CREATE TABLE system_menu LIKE work_workbench.system_menu; CREATE TABLE system_tenant_package(id BIGINT,menu_ids JSON); INSERT INTO system_tenant_package VALUES(99,JSON_ARRAY(971000,971001,971007));')
 run((ROOT/'deploy/mysql/64-independent-screen-instances.sql').read_text('utf8'))
 run((ROOT/'deploy/mysql/68-screen-relational-data.sql').read_text('utf8'))
 run((ROOT/'deploy/mysql/69-safety-screen-products.sql').read_text('utf8'))
 assert run('SELECT menu_ids FROM system_tenant_package WHERE id=99').strip()=='[971000, 971001, 971007]'
 assert run('SELECT COUNT(*) FROM system_menu WHERE id IN (971008,971009)').strip()=='2'
 assert run("SELECT COUNT(*) FROM information_schema.tables WHERE table_schema=DATABASE() AND table_name IN ('work_screen_monitor_point','work_screen_device_group','work_screen_alert_event','work_screen_response_resource','work_screen_observation','work_screen_risk_assessment')").strip()=='6'
 assert run('SELECT COUNT(*) FROM work_screen_instance').strip()=='0'
 print('PASS 6 typed tables, two product permission nodes, no copied data or expanded customer grants')
 (ROOT/'.runtime/safety-screens/qa/migration.json').write_text(json.dumps({'tables':6,'products':2,'customerGrantsPreserved':True,'automaticDemoRows':0}), 'utf8')
finally:
 assert name.startswith('qa_safety_') and len(name)==42
 sql('DROP DATABASE '+tick+name+tick)
