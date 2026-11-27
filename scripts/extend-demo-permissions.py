"""Apply demo-role additions through native APIs, also on installations whose role is created after migrations."""
from work_api import Api
api=Api()
roles=api('/system/role/page?pageNo=1&pageSize=100')['list']
role=next(r for r in roles if r['code']=='work_demo')
menus=api('/system/menu/list')
current=set(api('/system/permission/list-role-menus?roleId='+str(role['id'])))
safe_pages={930000,920100,920200,930010,930020,930030,930040,930050,930100,931010,931020,931021,932010,860,861,862,868,874,885,891,901,902,903,904,905,932,938,939,942,148,163,753,164,165,177,166,167,179}
safe_ai={'ai1:home:query','ai1:agent:query','ai1:knowledge:query','ai1:knowledge:search','ai1:knowledge-document:query','ai1:skill:query','ai1:session:my'}
safe_pages.update({932020,932021})
for menu in menus:
    p=menu.get('permission') or ''
    if menu['id'] in safe_pages or p in safe_ai or (p.startswith('iot:') and (p.endswith(':query') or p in {'iot:device:property-query','iot:device:message-query','iot:device:shadow-query','iot:alert-record:process'})):
        current.add(menu['id'])
api('/system/permission/assign-role-menu',{'roleId':role['id'],'menuIds':sorted(current)})
print('Native demo permissions refreshed through platform APIs')
