import importlib.util,json,sys
from pathlib import Path
sys.stdout.reconfigure(encoding='utf8')
spec=importlib.util.spec_from_file_location('demo',Path(__file__).with_name('pipe-demo-client.py'));m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
print(m.sql("SELECT id,parent_id,name,path,component FROM system_menu WHERE deleted=0 AND (component LIKE 'oa/file%' OR component LIKE 'hrm/employee%' OR component LIKE 'hrm/attendance/config%' OR component LIKE 'mes/dv/machinery%' OR component LIKE 'crm/customer%') ORDER BY id"))
for path in ['/hrm/employee/page?pageNo=1&pageSize=10','/oa/file-node/page?pageNo=1&pageSize=10&scope=1','/mes/dv/machinery/page?pageNo=1&pageSize=10']:
 try:
  result=m.admin.call(path);print(path,json.dumps(result,ensure_ascii=False)[:2200])
 except Exception as e:print(str(e))
