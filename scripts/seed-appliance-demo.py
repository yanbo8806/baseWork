"""Add one editable demonstration; existing customer changes and credentials are preserved."""
import json
from work_api import Api,ROOT
api=Api();state=api('/work/workspace/bootstrap')
app=next((x for x in state['apps'] if x['name']=='客户项目台账（演示）'),None)
created=app is None
if created:app=api('/work/workspace/apps',{'name':'客户项目台账（演示）'})
if not app['published_version']:app=api('/work/workspace/apps/'+app['id']+'/publish',{'revision':app['revision']})
if created:
    for name,department,budget,spent,status in [('客户服务升级','客户运营',80000,43000,'进行中'),('生产数字化改造','生产部',180000,125000,'进行中'),('员工技能培训','人力资源',25000,18000,'已完成')]:
        api('/work/workspace/apps/'+app['id']+'/records',dict(name=name,department=department,budget=budget,spent=spent,status=status))
(ROOT/'.runtime/appliance/demo.json').write_text(json.dumps({'appId':app['id']},ensure_ascii=False,indent=2),encoding='utf8')
print('Editable appliance demonstration ready; existing data preserved.')
