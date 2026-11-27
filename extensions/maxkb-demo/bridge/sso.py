"""Platform-owned designer sessions: one-use handoff, per-user identity and live revocation."""
import hashlib
import hmac
import html
import json
import os
from pathlib import Path
import re
import secrets
import urllib.request
import urllib.parse
import uuid

from django.core.cache import cache
from django.http import HttpResponse, JsonResponse
from django.urls import path
from django.views.decorators.csrf import csrf_exempt

def enabled():
    return os.environ.get('WORK_EDITION') == 'integrated'

def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()

def platform_origin(value):
    if not isinstance(value,str) or len(value)>320 or not re.fullmatch(r'https?://[a-zA-Z0-9.\-\[\]:]+',value):
        raise ValueError('Invalid platform origin')
    parsed=urllib.parse.urlsplit(value)
    expected=int(os.environ.get('WORK_PLATFORM_EXTERNAL_PORT','39490'))
    local=parsed.hostname in ('localhost','127.0.0.1','::1') and parsed.port==8080
    if not parsed.hostname or parsed.username or parsed.password or parsed.path or parsed.query or parsed.fragment or parsed.port!=expected and not local:
        raise ValueError('Invalid platform origin')
    return parsed

def no_store(response):
    response['Cache-Control'] = 'no-store, max-age=0'
    response['Referrer-Policy'] = 'no-referrer'
    response['X-Content-Type-Options'] = 'nosniff'
    return response

def denied(message='平台会话已结束或设计权限已变更，请从平台重新进入。'):
    return no_store(JsonResponse({'code':1002,'message':message,'data':None},status=401))

def trusted(request):
    secret = os.environ.get('WORK_BRIDGE_SECRET','')
    value = request.headers.get('Authorization','').removeprefix('Bearer ')
    return enabled() and bool(secret) and hmac.compare_digest(secret,value)

def introspect(state):
    endpoint = os.environ.get('WORK_SSO_CHECK_URL','')
    if not endpoint or state['tenant'] != int(os.environ.get('WORK_TENANT_ID','1')):
        raise ValueError('Invalid designer instance')
    request = urllib.request.Request(endpoint,data=json.dumps({'sessionId':state['sessionId']}).encode(),headers={
        'Content-Type':'application/json','tenant-id':str(state['tenant']),'X-Work-Sso-Secret':state['checkSecret']})
    with urllib.request.urlopen(request,timeout=5) as response:
        payload=json.load(response)
    identity=payload.get('data') or {}
    if payload.get('code')!=0 or identity.get('active') is not True or identity.get('tenant')!=state['tenant'] or identity.get('user')!=state['user'] or identity.get('role')!='WORKSPACE_MANAGE':
        raise ValueError('Platform session is not active')
    state['administrator']=identity.get('administrator') is True

@csrf_exempt
def issue(request):
    if request.method!='POST' or not trusted(request): return denied()
    try:
        if len(request.body)>4096: raise ValueError()
        data=json.loads(request.body)
        state={'sessionId':str(uuid.UUID(data['sessionId'])),'tenant':int(data['tenant']),'user':int(data['user']),
            'nickname':str(data.get('nickname','Work 用户'))[:70],'checkSecret':data['checkSecret'],
            'challenge':data['challenge'],'ttl':int(data['ttl']),'platformOrigin':str(data.get('platformOrigin',''))}
        platform_origin(state['platformOrigin'])
        if state['user']<=0 or not re.fullmatch(r'[a-f0-9]{64}',state['challenge']) or not re.fullmatch(r'[A-Za-z0-9_-]{43}',state['checkSecret']) or not 1<=state['ttl']<=28800:
            raise ValueError()
        introspect(state)
        code=secrets.token_urlsafe(32)
        cache.set('work:sso:grant:'+digest(code),state,timeout=60)
        return no_store(JsonResponse({'code':code}))
    except Exception:
        return denied('无法验证平台登录身份。')

def managed_user(tenant,user):
    from users.models import User
    return User.objects.filter(id=user,source='WORK_SSO',role='WORKSPACE_MANAGE',is_active=True).exists() and str(tenant)=='default'

def managed_auth(user):
    from common.constants.permission_constants import Auth
    from users.models import User
    user=User.objects.get(id=user.id,source='WORK_SSO',is_active=True)
    if user.role=='WORKSPACE_MANAGE':return Auth(['WORKSPACE_MANAGE','WORKSPACE_MANAGE:/WORKSPACE/default'],[])
    # Community resource permissions, kept fresh instead of inheriting workspace administration.
    from common.auth.handle.impl.user_token import get_permission_list
    from common.constants.cache_version import Cache_Version
    cache.delete(Cache_Version.PERMISSION_LIST.get_key(user_id=user.id),version=Cache_Version.PERMISSION_LIST.get_version())
    return Auth(['USER','USER:/WORKSPACE/default'],get_permission_list(user,None,None,None,None))

def sync_author(state):
    from users.models import User
    from application.models import Application
    from system_manage.models.workspace_user_permission import WorkspaceUserResourcePermission
    role='WORKSPACE_MANAGE' if state.get('administrator') else 'USER'
    user=User.objects.get(id=state['maxkbUser'],source='WORK_SSO')
    if user.role!=role:user.role=role;user.save(update_fields=['role'])
    if role=='USER':
        # Application designers see their own authored apps; sharing is controlled in Work.
        own=[str(v) for v in Application.objects.filter(user_id=user.id,workspace_id='default').values_list('id',flat=True)]
        WorkspaceUserResourcePermission.objects.filter(user_id=user.id,workspace_id='default',auth_target_type='APPLICATION').exclude(target__in=own).delete()
        for app in own:
            WorkspaceUserResourcePermission.objects.update_or_create(user_id=user.id,workspace_id='default',auth_target_type='APPLICATION',target=app,defaults={'auth_type':'RESOURCE_PERMISSION_GROUP','permission_list':['VIEW','MANAGE']})

def valid_native_token(token,details=None):
    """Used for both API tokens and file cookies. No positive revocation cache."""
    from common import signing
    from common.constants.cache_version import Cache_Version
    from users.models import User
    details=details or signing.loads(token)
    sid=details.get('work_sso_session')
    user_id=details.get('id') or details.get('user_id')
    if not sid:
        if user_id and User.objects.filter(id=user_id,source='WORK_SSO').exists():
            raise ValueError('Managed identities require a platform session')
        return None
    state=cache.get('work:sso:session:'+sid)
    if not enabled() or not state or str(state['maxkbUser'])!=str(user_id):
        raise ValueError('Designer session expired')
    version,get_key=Cache_Version.TOKEN.value
    if cache.get(get_key(state['token']),version=version) is None:
        raise ValueError('Designer session logged out')
    introspect(state)
    sync_author(state)
    return state

@csrf_exempt
def consume(request):
    if not enabled() or request.method!='POST': return denied()
    origin=request.headers.get('Origin','')
    if len(request.body)>4096: return denied('登录交接来源无效。')
    try:
        platform_origin(origin)
    except Exception: return denied('登录交接来源无效。')
    try:
        code=request.POST.get('code','');verifier=request.POST.get('verifier','')
        if not re.fullmatch(r'[A-Za-z0-9_-]{43}',code) or not re.fullmatch(r'[a-f0-9]{64}',verifier): raise ValueError()
        key='work:sso:grant:'+digest(code)
        state=cache.get(key)
        if not state or not hmac.compare_digest(state['challenge'],digest(verifier)): raise ValueError()
        if origin!=state.get('platformOrigin'): return denied('登录交接来源与平台实例不匹配。')
        # add is atomic in Redis, so two consumers cannot redeem the same handoff.
        if not cache.add('work:sso:used:'+digest(code),True,timeout=120): raise ValueError()
        cache.delete(key)
        introspect(state)
        from users.models import User
        from common import signing
        from common.constants.authentication_type import AuthenticationType
        from common.constants.cache_version import Cache_Version
        user_id=uuid.uuid5(uuid.NAMESPACE_URL,f'work-designer:{state["tenant"]}:{state["user"]}')
        user,created=User.objects.get_or_create(id=user_id,defaults={'username':f'work_{state["tenant"]}_{state["user"]}',
            'nick_name':f'{state["nickname"]} · Work {state["user"]}','role':'WORKSPACE_MANAGE' if state.get('administrator') else 'USER','source':'WORK_SSO','language':'zh-CN'})
        if user.source!='WORK_SSO' or not user.is_active: raise ValueError()
        if created:
            user.set_password(secrets.token_urlsafe(48));user.save()
        sync_author({**state,'maxkbUser':str(user.id)})
        sid=state['sessionId']
        token=signing.dumps({'username':user.username,'id':str(user.id),'email':None,
            'type':AuthenticationType.SYSTEM_USER.value,'work_sso_session':sid})
        version,get_key=Cache_Version.TOKEN.value
        cache.set(get_key(token),user,timeout=state['ttl'],version=version)
        cache.set('work:sso:session:'+sid,{**state,'maxkbUser':str(user.id),'token':token},timeout=state['ttl'])
        file_token=signing.dumps({'user_id':str(user.id),'type':AuthenticationType.SYSTEM_USER.value,'work_sso_session':sid})
        nonce=secrets.token_urlsafe(18)
        # The bearer belongs only to MaxKB; it is never a Work access/refresh token.
        home=state['platformOrigin']+'/t/'+str(state['tenant'])+'/ai-studio/apps'
        script='sessionStorage.setItem("work-sso-active","1");sessionStorage.setItem("work-sso-token",'+json.dumps(token)+');sessionStorage.setItem("work-sso-home",'+json.dumps(home)+');window.opener=null;location.replace("/admin/application");'
        response=HttpResponse('<!doctype html><html lang="zh-CN"><meta charset="utf-8"><title>进入应用设计器</title><p>正在进入应用设计器…</p><script nonce="'+nonce+'">'+script+'</script></html>',content_type='text/html; charset=utf-8')
        response['Content-Security-Policy']="default-src 'none'; script-src 'nonce-"+nonce+"'; base-uri 'none'; frame-ancestors 'none'"
        response.set_cookie('work_sso_file_auth',file_token,max_age=state['ttl'],path='/admin',httponly=True,secure=request.is_secure(),samesite='Lax')
        return no_store(response)
    except Exception:
        return denied('登录交接已过期或已使用，请返回平台重新点击“可视化搭建”。')

def status(request):
    if not enabled(): return denied()
    try:
        token=request.headers.get('Authorization','').removeprefix('Bearer ')
        state=valid_native_token(token)
        if not state: raise ValueError()
        return no_store(JsonResponse({'active':True,'user':state['user'],'tenant':state['tenant']}))
    except Exception: return denied()

def expired(request):
    home=os.environ.get('WORK_PLATFORM_HOME','http://localhost:8080/t/1/ai-studio/apps')
    page='''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>返回工作台</title>
<style>body{font:16px/1.8 system-ui;background:#f3f7f5;color:#234a3e;margin:0;display:grid;place-items:center;min-height:100vh}main{background:white;border:1px solid #dae7df;border-radius:18px;padding:42px;max-width:500px}h1{font-size:24px}p{color:#7b8e83}a{display:inline-block;background:#176b61;color:white;text-decoration:none;padding:10px 24px;border-radius:8px}</style>
<main><h1>请从工作台重新进入</h1><p>当前设计器会话已结束或权限发生变化。返回工作台后，使用已登录的平台账号继续。</p><a id="work-platform-home" href="HOME">返回 AI 应用工作台</a></main><script src="/work-sso/bootstrap.js"></script></html>'''.replace('HOME',html.escape(home,quote=True))
    return no_store(HttpResponse(page,content_type='text/html; charset=utf-8'))

def bootstrap_script(request):
    if not enabled(): return no_store(HttpResponse('',content_type='application/javascript'))
    return no_store(HttpResponse(Path('/opt/work-demo/assets/work-sso.js').read_text(),content_type='application/javascript; charset=utf-8'))

class WorkSsoMiddleware:
    def __init__(self,get_response): self.get_response=get_response
    def __call__(self,request):
        if not enabled(): return self.get_response(request)
        # The SSO session reaches every API and protected file read, not just the landing page.
        path_value=request.path
        if path_value.startswith('/chat/api/'):
            return no_store(JsonResponse({'code':403,'message':'请从 Work 应用中心登录使用此应用','data':None},status=403))
        if not path_value.startswith(('/admin/','/chat/api/')): return self.get_response(request)
        bearer=request.headers.get('Authorization','')
        file_cookie=request.COOKIES.get('work_sso_file_auth') or request.COOKIES.get('mk_file_auth')
        file_read='/oss/file/' in path_value or '/oss/get_url/' in path_value
        token=bearer[7:] if bearer.startswith('Bearer ') else file_cookie if file_read else None
        state=None
        if token:
            from common import signing
            try: details=signing.loads(token)
            except Exception: details={}
            if details.get('work_sso_session') or details.get('id') or details.get('user_id'):
                try: state=valid_native_token(token,details)
                except Exception: return denied()
        if state:
            if file_read and request.COOKIES.get('work_sso_file_auth'):
                request.COOKIES['mk_file_auth']=request.COOKIES['work_sso_file_auth']
            # Platform-managed users cannot create an alternative password login or edit their identity.
            if path_value.startswith(('/admin/api/user/current/','/admin/api/user/re_password','/admin/api/user_manage')):
                return no_store(JsonResponse({'code':403,'message':'账号和权限请在 Work 平台管理','data':None},status=403))
            if request.method not in ('GET','HEAD','OPTIONS') and path_value=='/admin/api/user/profile':
                return no_store(JsonResponse({'code':403,'message':'账号资料由 Work 平台管理','data':None},status=403))
        response=self.get_response(request)
        if state and path_value=='/admin/api/user/logout':
            cache.delete('work:sso:session:'+state['sessionId'])
            response.delete_cookie('work_sso_file_auth',path='/admin')
        return response

urlpatterns=[path('work-api/sso/issue',issue),path('work-sso/consume',consume),path('work-sso/status',status),
    path('work-sso/expired',expired),path('work-sso/bootstrap.js',bootstrap_script)]
