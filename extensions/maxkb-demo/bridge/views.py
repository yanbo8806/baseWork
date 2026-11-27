"""Authenticated single-run adapter and public demo landing page."""
import hmac
import json
import os
from pathlib import Path
import uuid
from django.core.cache import cache
from django.http import JsonResponse, HttpResponse
from django.urls import path
from django.views.decorators.csrf import csrf_exempt

STATE = Path('/opt/maxkb/work-demo.json')

def manifest():
    return json.loads(STATE.read_text()) if STATE.exists() else {'apps': []}

def landing(request):
    return HttpResponse(Path('/opt/work-demo/assets/index.html').read_text(), content_type='text/html; charset=utf-8')

def public_config(request):
    state = manifest()
    integrated = os.environ.get('WORK_EDITION') == 'integrated'
    return JsonResponse({'edition': 'integrated' if integrated else 'standalone', 'title':'Work AI 应用工作台',
        'apps': [{k: app[k] for k in ('code','name','description','question','designUrl','steps', *(() if integrated else ('chatUrl',))) if k in app} for app in state.get('apps',[])],
        'ready': bool(state.get('apps'))}, json_dumps_params={'ensure_ascii':False})

def authorized(request):
    secret = os.environ.get('WORK_BRIDGE_SECRET','')
    value = request.headers.get('Authorization','').removeprefix('Bearer ')
    return bool(secret) and hmac.compare_digest(value,secret)

@csrf_exempt
def run(request):
    if request.method != 'POST' or not authorized(request):
        return JsonResponse({'error':'unauthorized'}, status=401)
    try:
        if len(request.body)>60000:
            return JsonResponse({'error':'input too large'},status=400)
        data=json.loads(request.body)
        app=next((a for a in manifest().get('apps',[]) if a['code']==data.get('app')),None)
        if data.get('applicationId'):
            from application.models import Application,ApplicationVersion
            native=Application.objects.filter(id=data['applicationId'],workspace_id='default',is_publish=True).first()
            version=ApplicationVersion.objects.filter(application_id=data['applicationId']).order_by('-create_time').first()
            if not native or not version or str(version.id)!=data.get('version'):return JsonResponse({'error':'应用已更新或停止发布，请发布者重新确认版本'},status=409)
            app=next((a for a in manifest().get('apps',[]) if a['id']==str(native.id)),{'id':str(native.id),'code':'portal-native'})
            from work_bridge.catalog import connector_of
            app={**app,'connector':connector_of(version) or app.get('connector')}
        if not app or not isinstance(data.get('message'),str) or not 1<=len(data['message'])<=12000:
            return JsonResponse({'error':'invalid app or input'},status=400)
        run_id=str(uuid.UUID(data['runId']))
        tenant,user=int(data['tenant']),int(data['user'])
        if tenant!=int(os.environ.get('WORK_TENANT_ID','1')) or user<=0 or not cache.add('work:run:'+run_id,True,timeout=600):
            return JsonResponse({'error':'invalid or duplicate run'},status=409)
        from application.models import ChatUserType,ChatSourceChoices,ChatRecord
        from chat.serializers.chat import OpenChatSerializers,ChatSerializers
        identity=str(uuid.uuid5(uuid.NAMESPACE_URL,f'work:{tenant}:{user}'))
        auth={'application_id':app['id'],'chat_user_id':identity,'chat_user_type':ChatUserType.ANONYMOUS_USER.value,
              'ip_address':'-','source':{'type':ChatSourceChoices.API_CALL.value},'debug':False}
        chat_id=OpenChatSerializers(data=auth).open()
        cache.set('work:execution:'+str(chat_id),{'ticket':data.get('ticket',''),'tenant':tenant,'connector':app.get('connector')},timeout=180)
        try:
            response=ChatSerializers(data={**auth,'chat_id':str(chat_id)}).chat({'message':data['message'],'stream':True,'re_chat':False})
            chunks=[]
            failure=None
            for raw in response:
                for line in (raw.decode() if isinstance(raw,bytes) else raw).splitlines():
                    if not line.startswith('data:'): continue
                    try: event=json.loads(line[5:])
                    except ValueError: continue
                    if event.get('code',200) not in (0,200): failure='engine failed'
                    if event.get('operate') is True: chunks.append(event.get('content') or '')
            record=ChatRecord.objects.filter(chat_id=chat_id).order_by('-create_time').first()
            answer=''.join(chunks) or (record.answer_text if record else '')
            citations,steps=[],[]
            def collect(value):
                if isinstance(value,dict):
                    if value.get('name') and 'status' in value:
                        steps.append({k:value[k] for k in ('name','status','run_time','err_message') if k in value})
                    for paragraph in value.get('paragraph_list',[]):
                        if isinstance(paragraph,dict):
                            citations.append({k:paragraph[k] for k in ('id','title','content','document_name','knowledge_name','similarity') if k in paragraph})
                    for k,v in value.items():
                        if k!='paragraph_list': collect(v)
                elif isinstance(value,list):
                    for item in value: collect(item)
            collect(record.details if record else {})
            if failure or not answer or any(str(step.get('status','')) not in ('200','SUCCESS') for step in steps):
                return JsonResponse({'error':'引擎未完成，请在设计器运行记录中查看原因','steps':steps},status=502)
            return JsonResponse({'answer':answer,'chatId':str(chat_id),'citations':citations[:8],'steps':steps,
                'usage':{'input':getattr(record,'message_tokens',None),'output':getattr(record,'answer_tokens',None)},
                'engine':'MaxKB v2.10.10-lts'},json_dumps_params={'ensure_ascii':False})
        finally:
            cache.delete('work:execution:'+str(chat_id))
    except Exception:
        import logging
        logging.getLogger('maxkb').exception('Work demo execution failed')
        return JsonResponse({'error':'MaxKB 执行失败，请检查模型与工作流配置'},status=502)

urlpatterns=[path('',landing),path('work-demo/',landing),path('work-demo/config',public_config),path('work-api/run',run)]
from work_bridge.sso import urlpatterns as sso_urls
urlpatterns += sso_urls
from work_bridge.knowledge import urlpatterns as knowledge_urls
urlpatterns += knowledge_urls

from work_bridge.catalog import urlpatterns as catalog_urls
urlpatterns += catalog_urls
