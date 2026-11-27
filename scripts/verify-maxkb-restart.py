import json
from pathlib import Path
import subprocess
ROOT=Path(__file__).resolve().parents[1]
probe=json.loads((ROOT/'.runtime/maxkb/kit-engine-probe.json').read_text(encoding='utf-8'))
instance=(ROOT/'.runtime/maxkb/kit-check').resolve()
project=json.loads((instance/'compose.json').read_text(encoding='utf-8'))['name']
command=['docker','compose','-p',project,'-f',str(instance/'compose.json')]
script='''import sys,os,json
sys.path.insert(0,'/opt/maxkb-app/apps')
os.environ.setdefault('DJANGO_SETTINGS_MODULE','maxkb.settings')
import django
django.setup()
from application.models import ChatRecord,Application
from knowledge.models import Paragraph
print(json.dumps({'chatPersisted':ChatRecord.objects.filter(chat_id=CHAT_ID).exists(),'publishedApps':Application.objects.filter(is_publish=True).count(),'paragraphs':Paragraph.objects.count()}))
'''.replace('CHAT_ID',repr(probe['chatId']))
result=subprocess.run(command+['exec','-T','studio','python','-'],input=script.encode(),capture_output=True,check=True)
payload=json.loads(result.stdout.decode().splitlines()[-1])
assert payload['chatPersisted'] and payload['publishedApps']==3 and payload['paragraphs']==5,payload
(ROOT/'.runtime/maxkb/restart-verification.json').write_text(json.dumps(payload,indent=2),encoding='utf-8')
print('PASS independent kit preserves chat, three published apps and five knowledge paragraphs after restart.')
