import json,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
manifest=json.loads((ROOT/'.runtime/lowcode-agent.json').read_text(encoding='utf-8'))
script='''import sys,os,json,uuid
sys.path.insert(0,'/opt/maxkb-app/apps');os.environ.setdefault('DJANGO_SETTINGS_MODULE','maxkb.settings')
import django
django.setup()
from chat.serializers.chat import OpenChatSerializers,ChatSerializers
from application.models import ChatRecord,ChatUserType,ChatSourceChoices
auth={'application_id':APP_ID,'chat_user_id':str(uuid.uuid4()),'chat_user_type':ChatUserType.ANONYMOUS_USER.value,'ip_address':'-','source':{'type':ChatSourceChoices.API_CALL.value},'debug':False}
chat_id=OpenChatSerializers(data=auth).open()
response=ChatSerializers(data={**auth,'chat_id':str(chat_id)}).chat({'message':'请查询当前问卷收集数量和满意度选项分布，明确引用实时接口结果。','stream':True,'re_chat':False})
for chunk in response:pass
record=ChatRecord.objects.filter(chat_id=chat_id).latest('create_time')
print(json.dumps({'chatId':str(chat_id),'answer':record.answer_text,'details':record.details},ensure_ascii=False,default=str))
'''.replace('APP_ID',repr(manifest['applicationId']))
result=subprocess.run(['docker','exec','-i','work-maxkb-demo-integrated-1','python','-'],input=script.encode(),capture_output=True,timeout=210)
(ROOT/'.runtime/logs/collection-agent.log').write_bytes(result.stdout+result.stderr)
if result.returncode:print(result.stderr.decode('utf-8',errors='replace')[-2500:]);raise SystemExit(1)
data=json.loads(result.stdout.decode().splitlines()[-1]);(ROOT/'.runtime/lowcode-agent-verification.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
assert all(v.get('status')==200 for v in data['details'].values() if isinstance(v,dict) and 'status' in v),data['details']
assert 'Work 低代码业务接口实时查询' in json.dumps(data['details'],ensure_ascii=False),data['details']
print('PASS native MaxKB MCP workflow executes our scoped business API and generates a real answer.')
