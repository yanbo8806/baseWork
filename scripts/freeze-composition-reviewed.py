from pathlib import Path
import os,shutil,json,hashlib,datetime,zipfile,sys
from work_api import ROOT
version=sys.argv[1] if len(sys.argv)>1 else '2026.11.26.1';previous='2026.11.26.1' if version=='2026.11.26.2' else '2026.11.25.10'
old=ROOT/('deliverables/work-appliance-'+previous);new=ROOT/('deliverables/work-appliance-'+version);assert not new.exists()
jar=ROOT/'app/yudao/yudao-server/target/yudao-server.jar'
with zipfile.ZipFile(jar) as z:
 assert '实际写回结果'.encode() in z.read('BOOT-INF/classes/cn/iocoder/yudao/server/work/appliance/WorkApplicationResearch.class')
def copy(src,dst):
 if Path(src).stat().st_size>20*1024*1024:os.link(src,dst)
 else:shutil.copyfile(src,dst)
shutil.copytree(old,new,copy_function=copy,ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
target=new/'api/app.jar';target.unlink();shutil.copyfile(jar,target)
for kind in ['appliance','maxkb']:
 for suffix in ['backend','frontend']:shutil.copyfile(ROOT/('patches/'+kind+'-'+suffix+'.patch'),new/('appliance/source-patches/'+kind+'-'+suffix+'.patch'))
shutil.copyfile(ROOT/'docs/appliance-composition-20261125.md',new/'COMPOSITION-GUIDE.md')
m=json.loads((old/'release.json').read_text('utf8'));prior=m['files'];m.update(version=version,builtAt=datetime.datetime.now(datetime.timezone.utc).isoformat())
changed={'api/app.jar','COMPOSITION-GUIDE.md'}|{'appliance/source-patches/'+kind+'-'+suffix+'.patch' for kind in ['appliance','maxkb'] for suffix in ['backend','frontend']}
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for c in iter(lambda:f.read(4*1024*1024),b''):h.update(c)
 return h.hexdigest()
m['files']={p.relative_to(new).as_posix():sha(p) if p.relative_to(new).as_posix() in changed else prior[p.relative_to(new).as_posix()] for p in new.rglob('*') if p.is_file() and p.name!='release.json' and '__pycache__' not in p.parts and p.suffix!='.pyc'};(new/'release.json').write_text(json.dumps(m,ensure_ascii=False,indent=2),'utf8');print('Reviewed composition release sealed',flush=True)
