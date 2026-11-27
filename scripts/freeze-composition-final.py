"""Preserve sealed .9 and publish final editor correction/documentation as .10."""
from pathlib import Path
import os,shutil,json,hashlib,datetime
from work_api import ROOT
old=ROOT/'deliverables/work-appliance-2026.11.25.9';new=ROOT/'deliverables/work-appliance-2026.11.25.10';frontend=ROOT/'.runtime/appliance/web-composition-polished-dist';assert not new.exists() and (frontend/'index.html').exists()
def copy(src,dst):
 if Path(src).stat().st_size>20*1024*1024:os.link(src,dst)
 else:shutil.copyfile(src,dst)
shutil.copytree(old,new,copy_function=copy,ignore=lambda folder,names:[n for n in names if n=='__pycache__' or n.endswith('.pyc') or Path(folder)==old and n=='web']);shutil.copytree(frontend,new/'web')
shutil.copyfile(ROOT/'docs/appliance-composition-20261125.md',new/'COMPOSITION-GUIDE.md');shutil.copyfile(ROOT/'patches/appliance-frontend.patch',new/'appliance/source-patches/appliance-frontend.patch')
m=json.loads((old/'release.json').read_text('utf8'));previous=m['files'];m.update(version='2026.11.25.10',builtAt=datetime.datetime.now(datetime.timezone.utc).isoformat(),frontendMode='work; same-origin APIs; guided composition editor')
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for c in iter(lambda:f.read(4*1024*1024),b''):h.update(c)
 return h.hexdigest()
hashes={}
for p in new.rglob('*'):
 if p.is_file() and p.name!='release.json' and '__pycache__' not in p.parts and p.suffix!='.pyc':
  relative=p.relative_to(new).as_posix();original=old/relative
  hashes[relative]=previous[relative] if relative in previous and original.exists() and os.path.samefile(p,original) else sha(p)
m['files']=hashes;(new/'release.json').write_text(json.dumps(m,ensure_ascii=False,indent=2),'utf8');print('Final composition release sealed',flush=True)
