"""Real SSO protocol checks: permission, replay, identity, refresh, logout and revocation."""
import hashlib
import json
import os
import re
import secrets
import time
import urllib.request
import urllib.error
import urllib.parse
from work_api import Api,ROOT,sql

checks=[]
def check(name,condition=True):
    assert condition,name
    checks.append(name);print('PASS',name,flush=True)
opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))
platform_origins={}
def engine(path,token=None,data=None,origin=None,cookie=None):
    headers={}
    if token:headers['Authorization']='Bearer '+token
    if origin:headers['Origin']=origin
    if cookie:headers['Cookie']=cookie
    if data is not None:headers['Content-Type']='application/x-www-form-urlencoded'
    req=urllib.request.Request(os.environ.get('MAXKB_TEST_URL','http://localhost:8189')+path,headers=headers,data=urllib.parse.urlencode(data).encode() if data is not None else None)
    try:response=opener.open(req,timeout=20)
    except urllib.error.HTTPError as error:response=error
    body=response.read().decode()
    return response.status,body,dict(response.headers)
def grant(account,origin='http://localhost:8080'):
    verifier=secrets.token_hex(32)
    value=account('/work/ai-studio/designer-session',{'challenge':hashlib.sha256(verifier.encode()).hexdigest(),'origin':origin})
    platform_origins[value['code']]=origin
    return value,verifier
def consume(value,verifier,origin=None):
    browser_origin=origin or platform_origins[value['code']]
    return engine('/work-sso/consume',data={'code':value['code'],'verifier':verifier},origin=browser_origin)
def token_of(body):
    return json.loads(re.search(r'sessionStorage\.setItem\("work-sso-token",("[^"]+")\)',body).group(1))
admin=Api();demo=Api('demo')
check('administrator can design',admin('/work/ai-studio/bootstrap')['canDesign'])
check('run-only employee cannot design',not demo('/work/ai-studio/bootstrap')['canDesign'])
check('run-only employee cannot obtain handoff',demo('/work/ai-studio/designer-session',{'challenge':'a'*64,'origin':'http://localhost:8080'},raw=True)['code']==403)
value,verifier=grant(admin)
check('handoff contains only destination and one-use code',set(value)=={'action','code','expiresIn'} and value['expiresIn']==60 and '?' not in value['action'])
check('untrusted origin denied',consume(value,verifier,'http://other.example:39490')[0]==401)
check('wrong browser verifier denied',consume(value,'0'*64)[0]==401)
status,body,headers=consume(value,verifier)
check('valid local handoff succeeds',status==200)
check('handoff response cannot be cached','no-store' in headers.get('Cache-Control',''))
check('one-use handoff cannot be replayed',consume(value,verifier)[0]==401)
token=token_of(body)
file_cookie=headers.get('Set-Cookie','').split(';',1)[0]
status,body,_=engine('/admin/api/user/profile',token)
profile=json.loads(body)['data']
administrator_id=profile['id']
check('designer maps to a distinct platform identity',status==200 and profile['username']=='work_1_1' and profile['source']=='WORK_SSO')
check('designer has workspace access without global administrator',profile['role']==['WORKSPACE_MANAGE','WORKSPACE_MANAGE:/WORKSPACE/default'])
check('mapped identity cannot access account administration',engine('/admin/api/user_manage/1/10',token)[0]==403)
check('designer can read applications',engine('/admin/api/workspace/default/application/1/10',token)[0]==200)
refresh=sql("SELECT refresh_token FROM system_oauth2_access_token WHERE access_token='"+admin.headers['Authorization'][7:]+"'").strip()
new_tokens=admin('/system/auth/refresh-token?refreshToken='+urllib.parse.quote(refresh),{},raw=False)
admin.headers['Authorization']='Bearer '+new_tokens['accessToken']
check('platform token refresh preserves the designer session',engine('/work-sso/status',token)[0]==200)
admin('/system/auth/logout',{})
check('platform logout immediately blocks designer APIs',engine('/admin/api/user/profile',token)[0]==401)
check('platform logout invalidates designer heartbeat',engine('/work-sso/status',token)[0]==401)
check('platform logout blocks file-cookie access',engine('/admin/oss/file/00000000-0000-0000-0000-000000000000',cookie=file_cookie)[0]==401)
admin=Api()
public_origin='http://example.com:39490'
admin.headers['Origin']=public_origin
public_value,public_verifier=grant(admin,public_origin)
public_status,public_body,public_headers=consume(public_value,public_verifier)
check('public port mapping issues designer URL on the matching host and port',public_status==200 and 'http://example.com:39502/work-sso/consume' in public_value['action'])
check('designer returns to the originating platform',public_origin+'/t/1/ai-studio/apps' in public_body)
check('handoff lands on a relative designer path','location.replace("/admin/application")' in public_body)
pending_value,pending_verifier=grant(admin,public_origin)
check('MaxKB consumes SSO grants only from the issued public Origin',consume(pending_value,pending_verifier,'http://other.example:39490')[0]==401)
check('origin mismatch does not consume a valid grant',consume(pending_value,pending_verifier)[0]==200)
check('claimed origin must match the browser Origin',admin('/work/ai-studio/designer-session',{'challenge':'a'*64,'origin':'http://other.example:39490'},raw=True)['code']==403)
admin.headers.pop('Origin',None)
check('unsupported external platform port denied',admin('/work/ai-studio/designer-session',{'challenge':'a'*64,'origin':'http://example.com:39491'},raw=True)['code']==403)
roles=admin('/system/role/page?pageNo=1&pageSize=100')['list'];role=next(r for r in roles if r['code']=='work_demo')
menus=admin('/system/permission/list-role-menus?roleId='+str(role['id']))
try:
    admin('/system/permission/assign-role-menu',{'roleId':role['id'],'menuIds':sorted(set(menus)|{974004})})
    value,verifier=grant(demo);status,body,_=consume(value,verifier);employee_token=token_of(body)
    profile=json.loads(engine('/admin/api/user/profile',employee_token)[1])['data']
    check('authorized employee maps to their own distinct identity',profile['username']=='work_1_'+str(demo.user) and profile['id']!=administrator_id)
    check('employee design grant enables native workspace',engine('/admin/api/workspace/default/application/1/10',employee_token)[0]==200)
    admin('/system/permission/assign-role-menu',{'roleId':role['id'],'menuIds':menus})
    check('revoking design permission immediately denies API access',engine('/admin/api/user/profile',employee_token)[0]==401)
finally:
    admin('/system/permission/assign-role-menu',{'roleId':role['id'],'menuIds':menus})
value,verifier=grant(admin)
old=admin.headers['tenant-id'];admin.headers['tenant-id']='162'
try:check('cross-tenant handoff denied',admin('/work/ai-studio/designer-session',{'challenge':'a'*64,'origin':'http://localhost:8080'},raw=True)['code']==403)
finally:admin.headers['tenant-id']=old
access=admin.headers['Authorization'][7:]
sql("UPDATE work_ai_studio_sso_session SET expires_at=DATE_SUB(NOW(),INTERVAL 1 SECOND) WHERE tenant_id=1 AND user_id=1 AND refresh_token_hash=(SELECT SHA2(refresh_token,256) FROM system_oauth2_access_token WHERE access_token='"+access+"')")
check('expired platform binding cannot be consumed',consume(value,verifier)[0]==401)
private=json.loads((ROOT/'.runtime/maxkb/integrated-private.json').read_text(encoding='utf-8'))
check('responses contain no platform key or password',private['bridgeSecret'] not in body and private['adminPassword'] not in body)
(ROOT/'.runtime/maxkb/sso-protocol-verification.json').write_text(json.dumps({'checks':checks},ensure_ascii=False,indent=2),encoding='utf-8')
