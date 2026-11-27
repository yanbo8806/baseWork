"""Meaningful boundaries: independent users, owner scope, schema validation, snapshot/export and revocation."""
import json,uuid,time,urllib.request,http.cookiejar,urllib.error
from work_api import Api,ROOT
api=Api();checks=[]
def check(name,condition):
    assert condition,name
    checks.append(name);print('PASS',name,flush=True)
roles=api('/system/role/page?pageNo=1&pageSize=100')['list'];role=next(r for r in roles if r['code']=='work_demo')
menus=set(api('/system/permission/list-role-menus?roleId='+str(role['id'])));menus.update([976000,976001,976002,976003])
api('/system/permission/assign-role-menu',{'roleId':role['id'],'menuIds':sorted(menus)})
demo=Api('demo')
app=demo('/work/workspace/apps',{'name':'应用验收 '+uuid.uuid4().hex[:6]});id=app['id'];schema=app['schema']
def extend(node):
    if isinstance(node,dict):
        if node.get('type')=='form':node['body'].append({'type':'input-text','name':'reviewer','label':'复核人','required':True})
        for value in node.values():extend(value)
    elif isinstance(node,list):
        for value in node:extend(value)
extend(schema)
saved=demo('/work/workspace/apps/'+id,{'revision':app['revision'],'schema':schema},'PUT');demo('/work/workspace/apps/'+id+'/publish',{'revision':saved['revision']})
result=demo('/work/workspace/apps/'+id+'/records',{'name':'验证台账','department':'研发','budget':123.45,'spent':12,'status':'进行中','reviewer':'验收人员','unapproved':'no'})
record=demo('/work/workspace/apps/'+id+'/records')['items'][0]
check('custom field saved and unknown field discarded',record['reviewer']=='验收人员' and 'unapproved' not in record)
check('required custom field rejected',demo('/work/workspace/apps/'+id+'/records',{'name':'Missing'},raw=True)['code']==400)
changed={**record,'budget':200};demo('/work/workspace/apps/'+id+'/records/'+record['id'],changed,'PUT')
check('stale record revision rejected',demo('/work/workspace/apps/'+id+'/records/'+record['id'],changed,'PUT',raw=True)['code']==409)
check('stale schema revision rejected',demo('/work/workspace/apps/'+id,{'revision':app['revision'],'schema':schema},'PUT',raw=True)['code']==409)
bad={**schema,'onEvent':{'click':{'actions':[]}}}
check('untrusted schema events rejected',demo('/work/workspace/apps/'+id,{'revision':saved['revision'],'schema':bad},'PUT',raw=True)['code']==400)
admin_app=api('/work/workspace/bootstrap')['apps'][0]
if admin_app['owner_id']==demo.user:admin_app=next(x for x in api('/work/workspace/bootstrap')['apps'] if x['owner_id']!=demo.user)
check('other owner application inaccessible',demo('/work/workspace/apps/'+admin_app['id'],raw=True)['code']!=0)
check('ordinary user cannot open database/BI author session',demo('/work/workspace/tool-session',{},raw=True)['code']!=0)
source=next(x for x in api('/work/workspace/bootstrap')['sources'] if x['responses']>0)
key=uuid.uuid4().hex;payload={'sourceId':source['id'],'requestKey':key,'includeAi':False}
report=api('/work/workspace/reports',payload)
check('report retries are idempotent',api('/work/workspace/reports',payload)['id']==report['id'])
check('all authorized responses included',report['snapshot']['sampleCount']==source['responses'])
for _ in range(40):
    report=api('/work/workspace/reports/'+report['id'])
    if report['status'] not in ['QUEUED','RUNNING']:break
    time.sleep(1)
check('report background job completed',report['status']=='COMPLETED')
for fmt,magic in [('docx',b'PK'),('xlsx',b'PK'),('pdf',b'%PDF')]:
    data=urllib.request.urlopen(urllib.request.Request(api.base+'/work/workspace/reports/'+report['id']+'/export?format='+fmt,headers=api.headers)).read()
    check(fmt+' export has correct signature',data.startswith(magic))
    (ROOT/('.runtime/appliance/verified-report.'+fmt)).write_bytes(data)
check('other owner report inaccessible',demo('/work/workspace/reports/'+report['id'],raw=True)['code']!=0)
jar=http.cookiejar.CookieJar();opener=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))
opener.open(urllib.request.Request(api.base+'/work/workspace/tool-session',data=b'{}',headers=api.headers)).read()
check('authenticated BI gateway works',opener.open('http://127.0.0.1:8080/workspace/bi/api/v1/me/').status==200)
api('/system/auth/logout',{})
try:opener.open('http://127.0.0.1:8080/workspace/bi/api/v1/me/');revoked=False
except urllib.error.HTTPError as e:revoked=e.code==401
check('Work logout revokes tool gateway session',revoked)
try:urllib.request.urlopen(urllib.request.Request('http://127.0.0.1:8080/workspace/database/',headers={'X-User':'work_1_1','X-Team':'admin'}));blocked=False
except urllib.error.HTTPError as e:blocked=e.code==401
check('spoofed identity headers without Work session rejected',blocked)
(ROOT/'.runtime/appliance/api-verification.json').write_text(json.dumps({'checks':checks,'reportId':report['id'],'appId':id},ensure_ascii=False,indent=2),encoding='utf8')
