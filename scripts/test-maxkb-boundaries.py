"""Verify bridge authentication, per-employee business scope, and withdrawal of access."""
import json
import time
import uuid
import urllib.request
import urllib.error
from work_api import Api,ROOT,sql
api=Api();demo=Api('demo');checks=[]
def check(name,condition):
    assert condition,name
    checks.append(name);print('PASS',name,flush=True)
opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))
for port in (8188,8189):
    req=urllib.request.Request(f'http://127.0.0.1:{port}/work-api/run',data=b'{}',headers={'Content-Type':'application/json'})
    try:response=opener.open(req);status=response.status
    except urllib.error.HTTPError as e:status=e.code
    check('unauthenticated bridge denied on '+str(port),status==401)
integrated=json.load(opener.open('http://127.0.0.1:8189/work-demo/config'))
check('integrated public catalogue contains no anonymous chat link',all('chatUrl' not in a for a in integrated['apps']))
rows=demo('/work/ai-studio/bootstrap')['customers']
allowed={int(v) for v in sql('SELECT id FROM crm_customer WHERE tenant_id=1 AND deleted=0 AND owner_user_id='+str(demo.user)).split()}
check('employee customer chooser is limited to responsible customers',all(c['id'] in allowed for c in rows))
forbidden=[int(v) for v in sql('SELECT id FROM crm_customer WHERE tenant_id=1 AND deleted=0 AND owner_user_id<>'+str(demo.user)+' LIMIT 1').split()]
if forbidden:
    check('employee cannot generate a draft for another owner',demo('/work/ai-studio/applications/followup/runs',{'message':'验证范围','customerId':forbidden[0],'requestKey':uuid.uuid4().hex},raw=True)['code']==403)
run=demo('/work/ai-studio/applications/knowledge/runs',{'message':'报销时需要哪些材料？','requestKey':uuid.uuid4().hex})
roles=api('/system/role/page?pageNo=1&pageSize=100')['list'];role=next(r for r in roles if r['code']=='work_demo')
menus=api('/system/permission/list-role-menus?roleId='+str(role['id']))
try:
    api('/system/permission/assign-role-menu',{'roleId':role['id'],'menuIds':[m for m in menus if m!=974002]})
    check('revoking run access immediately blocks result reads',demo('/work/ai-studio/runs/'+run['id'],raw=True)['code']==403)
    check('revoked user cannot start another run',demo('/work/ai-studio/applications/knowledge/runs',{'message':'test','requestKey':uuid.uuid4().hex},raw=True)['code']==403)
    for _ in range(80):
        state=sql("SELECT status FROM work_ai_studio_run WHERE id='"+run['id']+"'").strip()
        if state not in ('RUNNING','QUEUED'):break
        time.sleep(2)
    check('in-flight run fails after access is withdrawn',state=='FAILED')
finally:
    api('/system/permission/assign-role-menu',{'roleId':role['id'],'menuIds':menus})
check('completed runs retain no callable ticket',sql("SELECT COUNT(*) FROM work_ai_studio_run WHERE status NOT IN ('QUEUED','RUNNING') AND ticket_hash IS NOT NULL").strip()=='0')
(ROOT/'.runtime/maxkb/boundary-verification.json').write_text(json.dumps({'checks':checks},ensure_ascii=False,indent=2),encoding='utf-8')
