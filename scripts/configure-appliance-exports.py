"""Only curated business summary fields reach the read-only analysis database."""
from work_api import ROOT,sql
env=dict(line.split('=',1) for line in (ROOT/'deploy/.env').read_text('utf8').splitlines() if '=' in line and not line.startswith('#'))
database=env.get('MYSQL_DATABASE','work_workbench')
import re
assert re.fullmatch('[a-zA-Z0-9_]+',database)
sql("CREATE OR REPLACE SQL SECURITY DEFINER VIEW work_export_business_records AS SELECT r.id,a.name AS application_name,r.entity_key,JSON_OBJECT('name',JSON_UNQUOTE(JSON_EXTRACT(r.data_json,'$.name')),'amount',COALESCE(JSON_EXTRACT(r.data_json,'$.amount'),JSON_EXTRACT(r.data_json,'$.budget'),0)) AS data_json,r.workflow_state,r.created_at FROM work_workspace_row r JOIN work_workspace_app a ON a.id=r.app_id AND a.tenant_id=r.tenant_id WHERE r.tenant_id=1; GRANT SELECT ON "+database+".work_export_business_records TO 'work_workspace_export'@'%';")
print('Added curated business summary export; source user retains SELECT-only grants.')
