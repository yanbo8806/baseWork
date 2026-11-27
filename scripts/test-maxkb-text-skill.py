"""Verify the small text-skill adapter preserves the ordinary executor's scope and fallback."""
import subprocess
from work_api import ROOT
script='''import os,sys,io,zipfile,json
sys.path.insert(0,'/opt/maxkb-app/apps');os.environ.setdefault('DJANGO_SETTINGS_MODULE','maxkb.settings')
import django
django.setup()
from tools.models import Tool
from knowledge.models import File
from work_bridge.text_skills import load_instruction_skills
from django.db import transaction
t=Tool.objects.get(name='培训方案编制 Skill',workspace_id='default');tid=str(t.id);checks=[]
def check(name,ok):
 assert ok,name
 checks.append(name)
loaded,remaining=load_instruction_skills([tid],'default');check('auth-scoped enabled text skill is read from the actual file',len(loaded)==1 and not remaining and 'name: training-brief' in loaded[0]['content'])
check('another workspace cannot load the skill',load_instruction_skills([tid],'other')==([],[tid]))
os.environ['WORK_TEXT_SKILL_MODE']='0';check('explicit native-mode switch preserves original skill execution',load_instruction_skills([tid],'default')==([],[tid]));os.environ.pop('WORK_TEXT_SKILL_MODE')
with transaction.atomic():
 t.is_active=False;t.save();check('disabled skill cannot be loaded',load_instruction_skills([tid],'default')==([],[tid]));t.is_active=True;t.save()
 t.label='';t.save();check('ordinary unmarked skills retain native execution',load_instruction_skills([tid],'default')==([],[tid]));t.label='WORK_DEMO_TEXT_SKILL';t.save()
 buffer=io.BytesIO()
 with zipfile.ZipFile(buffer,'w') as z:z.writestr('demo/SKILL.md','---\\nname: demo\\n---\\ntext');z.writestr('demo/script.py','print(1)')
 f=File(file_name='adapter-test.zip',source_type='TOOL',source_id=tid,meta={'skill_file':True});f.save(buffer.getvalue());t.code=str(f.id);t.save();check('skills containing scripts retain the native sandbox executor',load_instruction_skills([tid],'default')==([],[tid]))
 transaction.set_rollback(True)
print(json.dumps({'checks':checks},ensure_ascii=False))
'''
r=subprocess.run(['docker','exec','-i','work-maxkb-demo-integrated-1','python','-'],input=script.encode(),capture_output=True,timeout=50)
if r.returncode:print(r.stderr.decode()[-2000:]);raise SystemExit(1)
(ROOT/'.runtime/maxkb/text-skill-verification.json').write_bytes(r.stdout.splitlines()[-1]);print('PASS 6 instruction-skill scope and native fallback checks')
