"""Publish the Work-mode relative-API frontend without mutating previous releases."""
from pathlib import Path
import json,shutil,os,hashlib,datetime
from work_api import ROOT
old=ROOT/'deliverables/work-appliance-2026.11.25.7';new=ROOT/'deliverables/work-appliance-2026.11.25.8';frontend=ROOT/'.runtime/appliance/web-business-work-dist';assert not new.exists() and (frontend/'index.html').exists()
# Guard against packaging the upstream production API host instead of Work's same-origin build.
for p in (frontend/'assets').glob('*.js'):
 text=p.read_text('utf8')
 if 'http://localhost:48080/admin-api' in text:raise RuntimeError('Nonportable frontend API base detected')
def copy(src,dst):
 if Path(src).stat().st_size>20*1024*1024:os.link(src,dst)
 else:shutil.copyfile(src,dst)
shutil.copytree(old,new,copy_function=copy,ignore=lambda folder,names:[n for n in names if n=='__pycache__' or n.endswith('.pyc') or Path(folder)==old and n=='web'])
shutil.copytree(frontend,new/'web')
m=json.loads((new/'release.json').read_text('utf8'));m['version']='2026.11.25.8';m['builtAt']=datetime.datetime.now(datetime.timezone.utc).isoformat();m['frontendMode']='work; relative admin-api endpoint'
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for chunk in iter(lambda:f.read(1024*1024),b''):h.update(chunk)
 return h.hexdigest()
m['files']={p.relative_to(new).as_posix():sha(p) for p in new.rglob('*') if p.is_file() and p.name!='release.json' and '__pycache__' not in p.parts and p.suffix!='.pyc'};(new/'release.json').write_text(json.dumps(m,ensure_ascii=False,indent=2),'utf8');print('Portable Work frontend release frozen',flush=True)
