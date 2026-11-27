"""Published native application metadata, never engine credentials or knowledge content."""
import json,os,uuid
from django.http import JsonResponse
from django.urls import path
from django.views.decorators.csrf import csrf_exempt
from work_bridge.views import authorized

def connector_of(version):
 values={n.get('properties',{}).get('node_data',{}).get('work_connector') for n in (version.work_flow or {}).get('nodes',[]) if n.get('type')=='tool-node'}-{None,''}
 if len(values)>1:raise ValueError('An application must use one reviewed business connector')
 value=next(iter(values),'')
 if value not in ('','workspace','sales','customer'):raise ValueError('Unknown business connector')
 return value

@csrf_exempt
def catalog(request):
 if request.method!='POST' or not authorized(request):return JsonResponse({'error':'unauthorized'},status=401)
 try:
  data=json.loads(request.body)
  if int(data['tenant'])!=int(os.environ.get('WORK_TENANT_ID','1')):raise ValueError()
  from application.models import Application,ApplicationVersion
  rows=Application.objects.filter(workspace_id='default',is_publish=True)
  if not data.get('admin',False):rows=rows.filter(user_id=uuid.uuid5(uuid.NAMESPACE_URL,f'work-designer:{int(data["tenant"])}:{int(data["user"])}'))
  from work_bridge.views import manifest
  templates={a["id"]:a for a in manifest().get("apps",[])}
  items=[]
  for app in rows.order_by('name')[:200]:
   version=ApplicationVersion.objects.filter(application_id=app.id).order_by('-create_time').first()
   if version:items.append({'id':str(app.id),'name':app.name,'description':app.desc,'version':str(version.id),'publishedAt':str(app.publish_time),'type':app.type,'connector':connector_of(version) or templates.get(str(app.id),{}).get('connector','')})
  return JsonResponse({'items':items},json_dumps_params={'ensure_ascii':False})
 except Exception:return JsonResponse({'error':'catalog unavailable'},status=400)

urlpatterns=[path('work-api/catalog',catalog)]
