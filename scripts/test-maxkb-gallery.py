"""Run every native workflow through the real model, preserving runtime node evidence."""
import json,subprocess,argparse
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser();parser.add_argument('--edition',default='integrated');parser.add_argument('--code');args=parser.parse_args()
manifest=json.loads((ROOT/f'.runtime/maxkb/gallery-{args.edition}.json').read_text(encoding='utf-8'))
results=[]
for app in manifest['apps']:
 if args.code and app['code']!=args.code:continue
 script='''import sys,os,json,uuid
sys.path.insert(0,'/opt/maxkb-app/apps');os.environ.setdefault('DJANGO_SETTINGS_MODULE','maxkb.settings')
import django
django.setup()
from chat.serializers.chat import OpenChatSerializers,ChatSerializers
from application.models import ChatRecord,ChatUserType,ChatSourceChoices
auth={'application_id':APP_ID,'chat_user_id':str(uuid.uuid4()),'chat_user_type':ChatUserType.ANONYMOUS_USER.value,'ip_address':'-','source':{'type':ChatSourceChoices.API_CALL.value},'debug':False}
chat_id=OpenChatSerializers(data=auth).open()
response=ChatSerializers(data={**auth,'chat_id':str(chat_id)}).chat({'message':QUESTION,'stream':True,'re_chat':False})
for chunk in response:pass
record=ChatRecord.objects.filter(chat_id=chat_id).latest('create_time')
print(json.dumps({'name':APP_NAME,'chatId':str(chat_id),'answer':record.answer_text,'details':record.details},ensure_ascii=False,default=str))
'''.replace('APP_ID',repr(app['id'])).replace('QUESTION',repr(app['question'])).replace('APP_NAME',repr(app['name']))
 print('Running',app['code'],flush=True)
 r=subprocess.run(['docker','exec','-i','-e','LANGCHAIN_OPENAI_STREAM_CHUNK_TIMEOUT_S=300','work-maxkb-demo-'+args.edition+'-1','python','-'],input=script.encode(),capture_output=True,timeout=600)
 (ROOT/f'.runtime/logs/gallery-{args.edition}-{app["code"]}.log').write_bytes(r.stdout+r.stderr)
 if r.returncode:print(r.stderr.decode('utf-8',errors='replace')[-2200:]);raise SystemExit(1)
 value=json.loads(r.stdout.decode().splitlines()[-1]);(ROOT/f'.runtime/maxkb/gallery-run-{args.edition}-{app["code"]}.json').write_text(json.dumps(value,ensure_ascii=False,indent=2),encoding='utf-8')
 def nodes(value):
  found=[]
  if isinstance(value,dict):
   if 'status' in value and 'node_id' in value:found.append(value)
   for key,child in value.items():
    if key=='details':found+=nodes(child)
   if 'node_id' not in value:
    for child in value.values():
     if isinstance(child,dict):found+=nodes(child)
  return found
 statuses=nodes(value['details'])
 failures=[{'name':v.get('name'),'status':v.get('status'),'error':v.get('err_message')} for v in statuses if v['status']!=200]
 if failures:print(json.dumps(failures,ensure_ascii=False));raise SystemExit(1)
 assert value['answer'];print('PASS',app['code'],len(statuses),'nodes',flush=True);results.append({'code':app['code'],'nodes':len(statuses)})
 if app['code'] in ('training-planner','quality-reviewer'):
  skill='training-brief' if app['code']=='training-planner' else 'quality-review'
  assert any('name: '+skill in v.get('system','') for v in statuses),'Bound SKILL.md was not loaded into the executed model context'
  print('PASS bound skill instructions present in the executed system prompt',flush=True)
print('Completed',len(results),'native agents')
