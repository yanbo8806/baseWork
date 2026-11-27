import json,subprocess
from work_api import ROOT
for edition in ('standalone','integrated'):
 container='work-maxkb-demo-'+edition+'-1'
 for path,destination in [('extensions/maxkb-demo/gallery','/opt/work-demo/gallery'),('extensions/maxkb-demo/seed_gallery.py','/opt/work-demo/seed_gallery.py')]:
  source=str(ROOT/path)+('/.' if (ROOT/path).is_dir() else '')
  subprocess.run(['docker','cp',source,container+':'+destination],check=True,capture_output=True)
 result=subprocess.run(['docker','exec',container,'python','/opt/work-demo/seed_gallery.py'],capture_output=True,timeout=240)
 (ROOT/f'.runtime/logs/maxkb-gallery-{edition}.log').write_bytes(result.stdout+result.stderr)
 if result.returncode:print(result.stderr.decode('utf-8',errors='replace')[-3000:]);raise SystemExit(1)
 value=json.loads(result.stdout.decode().splitlines()[-1]);(ROOT/f'.runtime/maxkb/gallery-{edition}.json').write_text(json.dumps(value,ensure_ascii=False,indent=2),encoding='utf-8')
 print(edition,len(value['apps']),'agents;',len(value['tools']),'native assets;',len(value['toolTests']),'executed tools',flush=True)
