from pathlib import Path
import json,shutil,os,hashlib,datetime,subprocess
from work_api import ROOT
old=ROOT/'deliverables/work-appliance-2026.11.25.6';new=ROOT/'deliverables/work-appliance-2026.11.25.7';assert not new.exists()
def copy(src,dst):
 if Path(src).stat().st_size>20*1024*1024:os.link(src,dst)
 else:shutil.copyfile(src,dst)
def ignored(folder,names):return [n for n in names if n=='__pycache__' or n.endswith('.pyc') or Path(folder)==old and n=='web']
shutil.copytree(old,new,copy_function=copy,ignore=ignored)
target=new/'api/app.jar';target.unlink();shutil.copyfile(ROOT/'app/yudao/yudao-server/target/yudao-server.jar',target)
shutil.copytree(ROOT/'.runtime/appliance/web-business-dist',new/'web')
for source,target in [('scripts/install-appliance.py','install-appliance.py'),('docs/appliance-business-update-20261125.md','BUSINESS-GUIDE.md')]:
 if (ROOT/source).exists():shutil.copyfile(ROOT/source,new/target)
# Keep license text distributed with the exact source revision alongside extension sources.
license_path=ROOT/'.runtime/maxkb/upstream-LICENSE'
if license_path.exists():shutil.copyfile(license_path,new/'licenses/maxkb-LICENSE')
m=json.loads((new/'release.json').read_text('utf8'));m['version']='2026.11.25.7';m['builtAt']=datetime.datetime.now(datetime.timezone.utc).isoformat()
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for chunk in iter(lambda:f.read(1024*1024),b''):h.update(chunk)
 return h.hexdigest()
m['files']={p.relative_to(new).as_posix():sha(p) for p in new.rglob('*') if p.is_file() and p.name!='release.json' and '__pycache__' not in p.parts and p.suffix!='.pyc'};(new/'release.json').write_text(json.dumps(m,ensure_ascii=False,indent=2),'utf8');print('Final business release frozen',flush=True)
