"""Bind only the platform demo tenant; preserve existing role permissions."""
import json
from work_api import Api,ROOT
api=Api()
private=json.loads((ROOT/'.runtime/maxkb/integrated-private.json').read_text('utf-8'))
api('/work/ai-studio/config',{'baseUrl':'http://work-maxkb-demo-integrated-1:8080','key':private['bridgeSecret']},method='PUT')
roles=api('/system/role/page?pageNo=1&pageSize=100')['list']
role=next(r for r in roles if r['code']=='work_demo')
menus=set(api('/system/permission/list-role-menus?roleId='+str(role['id'])))
menus.update({974000,974001,974002})
api('/system/permission/assign-role-menu',{'roleId':role['id'],'menuIds':sorted(menus)})
print('Platform tenant bound; demo role granted app read/run; other tenants remain unbound.')
