"""Create a fresh same-schema release without mutating any prior hardlinked file."""
from pathlib import Path
import json,shutil,os,hashlib,datetime,sys
from work_api import ROOT
version=sys.argv[1] if len(sys.argv)>1 else '2026.11.26.4'
old=ROOT/'deliverables/work-appliance-2026.11.26.3';new=ROOT/('deliverables/work-appliance-'+version)
assert not new.exists(),'Choose a fresh immutable version'
frontend=ROOT/'.runtime/appliance/web-unified-final-dist';assert (frontend/'index.html').is_file()
for p in (frontend/'assets').glob('*.js'):
 if 'http://localhost:48080/admin-api' in p.read_text('utf8'):raise RuntimeError('Frontend must use same-origin Work mode')
def copy(src,dst):
 if Path(src).stat().st_size>20*1024*1024:os.link(src,dst)
 else:shutil.copyfile(src,dst)
shutil.copytree(old,new,copy_function=copy,ignore=lambda folder,names:[n for n in names if n=='__pycache__' or n.endswith('.pyc') or Path(folder)==old and n=='web'])
def replace(src,relative):
 target=new/relative;target.parent.mkdir(parents=True,exist_ok=True)
 if target.exists():target.unlink()
 shutil.copyfile(src,target)
replace(ROOT/'app/yudao/yudao-server/target/yudao-server.jar','api/app.jar');shutil.copytree(frontend,new/'web')
for prefix in ['appliance','maxkb','lowcode']:
 for suffix in ['backend','frontend']:replace(ROOT/('patches/'+prefix+'-'+suffix+'.patch'),'appliance/source-patches/'+prefix+'-'+suffix+'.patch')
replace(ROOT/'docs/unified-workspace-20261126.md','UNIFIED-WORKSPACE.md')
prior=json.loads((old/'release.json').read_text('utf8'));m=json.loads((new/'release.json').read_text('utf8'));m['version']=version;m['builtAt']=datetime.datetime.now(datetime.timezone.utc).isoformat()
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for chunk in iter(lambda:f.read(4*1024*1024),b''):h.update(chunk)
 return h.hexdigest()
hashes={}
for p in new.rglob('*'):
 if not p.is_file() or p.name=='release.json' or '__pycache__' in p.parts or p.suffix=='.pyc':continue
 relative=p.relative_to(new).as_posix();original=old/relative
 hashes[relative]=prior['files'][relative] if relative in prior['files'] and original.exists() and os.path.samefile(p,original) else sha(p)
m['files']=hashes;(new/'release.json').write_text(json.dumps(m,ensure_ascii=False,indent=2),'utf8')
assert sha(old/'api/app.jar')==prior['files']['api/app.jar']
print('Unified workspace release sealed',version,flush=True)
