from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];BASE=ROOT/'app/yudao/yudao-server/src/main/java/cn/iocoder/yudao/server/work'
p=BASE/'aistudio/WorkAiStudioSso.java';s=p.read_text('utf8');old='return Map.of("active",true,"tenant",tenant,"user",user,"role","WORKSPACE_MANAGE");';assert old in s;s=s.replace(old,'''boolean admin=jdbc.queryForObject("SELECT COUNT(*) FROM system_user_role ur JOIN system_role r ON r.id=ur.role_id AND r.tenant_id=? AND r.status=0 AND r.deleted=0 WHERE ur.user_id=? AND ur.deleted=0 AND r.code IN ('super_admin','tenant_admin')",Integer.class,tenant,user)>0;
        return Map.of("active",true,"tenant",tenant,"user",user,"role","WORKSPACE_MANAGE","administrator",admin);''');p.write_text(s,'utf8')
p=ROOT/'extensions/maxkb-demo/bridge/sso.py';s=p.read_text('utf8');s=s.replace("        raise ValueError('Platform session is not active')","        raise ValueError('Platform session is not active')\n    state['administrator']=identity.get('administrator') is True",1)
a=s.index('def managed_user(');b=s.index('def valid_native_token(',a)
s=s[:a]+'''def managed_user(tenant,user):
    from users.models import User
    return User.objects.filter(id=user,source='WORK_SSO',role='WORKSPACE_MANAGE',is_active=True).exists() and str(tenant)=='default'

def managed_auth(user):
    from common.constants.permission_constants import Auth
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

''' + s[b:]
s=s.replace('    introspect(state)\n    return state','    introspect(state)\n    sync_author(state)\n    return state')
s=s.replace("'role':'WORKSPACE_MANAGE','source':'WORK_SSO'","'role':'WORKSPACE_MANAGE' if state.get('administrator') else 'USER','source':'WORK_SSO'")
s=s.replace("        sid=state['sessionId']","        sync_author({**state,'maxkbUser':str(user.id)})\n        sid=state['sessionId']",1)
s=s.replace("        path_value=request.path","        path_value=request.path\n        if path_value.startswith('/chat/api/'):\n            return no_store(JsonResponse({'code':403,'message':'请从 Work 应用中心登录使用此应用','data':None},status=403))",1)
p.write_text(s,'utf8')
p=BASE/'appliance/WorkPortalService.java';s=p.read_text('utf8');old='JsonNode grants=input.path("grants");validateGrants(grants);';s=s.replace(old,old+'''if("AI".equals(entry.get("kind")))for(JsonNode g:grants)if(g.path("canDesign").asBoolean()||g.path("canData").asBoolean()||g.path("canPublish").asBoolean())throw new IllegalArgumentException("AI应用此处配置使用范围；设计与日志由创建者和企业管理员管理");''');p.write_text(s,'utf8')
# Use the manifest connector for the seeded business agents, preserving their scoped callback.
p=ROOT/'extensions/maxkb-demo/bridge/views.py';s=p.read_text('utf8').replace("app={'id':str(native.id),'code':'portal-native'}","app=next((a for a in manifest().get('apps',[]) if a['id']==str(native.id)),{'id':str(native.id),'code':'portal-native'})");p.write_text(s,'utf8')
print('Native author sessions use community resource permissions; public chat requires Work entry')
