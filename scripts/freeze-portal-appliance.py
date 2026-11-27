"""Seal a fresh immutable offline bundle, preserving the prior release and customer volumes."""
from pathlib import Path
import json,shutil,os,hashlib,datetime,subprocess,sys
from work_api import ROOT
from standalone_sql import digest
version=sys.argv[1] if len(sys.argv)>1 else '2026.11.26.3';old=ROOT/'deliverables/work-appliance-2026.11.26.2';new=ROOT/('deliverables/work-appliance-'+version);assert not new.exists()
frontend=ROOT/'.runtime/appliance/web-portal-dist';assert (frontend/'index.html').is_file()
for p in (frontend/'assets').glob('*.js'):
 if 'http://localhost:48080/admin-api' in p.read_text('utf8'):raise RuntimeError('Frontend must use same-origin Work mode')
def copy(src,dst):
 if Path(src).stat().st_size>20*1024*1024:os.link(src,dst)
 else:shutil.copyfile(src,dst)
shutil.copytree(old,new,copy_function=copy,ignore=lambda folder,names:[n for n in names if n=='__pycache__' or n.endswith('.pyc') or Path(folder)==old and n in ('web','image-updates.tar')])
def replace(source,relative):
 target=new/relative;target.parent.mkdir(parents=True,exist_ok=True)
 if target.exists():target.unlink()
 shutil.copyfile(source,target)
replace(ROOT/'app/yudao/yudao-server/target/yudao-server.jar','api/app.jar');shutil.copytree(frontend,new/'web')
replace(ROOT/'scripts/install-appliance.py','install-appliance.py');replace(ROOT/'deploy/modules.json','modules.json')
for file in (ROOT/'deploy/appliance').glob('*'):
 if file.is_file():replace(file,'appliance/configuration/'+file.name)
for prefix in ['appliance','maxkb','lowcode']:
 for suffix in ['backend','frontend']:replace(ROOT/('patches/'+prefix+'-'+suffix+'.patch'),'appliance/source-patches/'+prefix+'-'+suffix+'.patch')
for file in (ROOT/'extensions/maxkb-demo').rglob('*'):
 if file.is_file() and '__pycache__' not in file.parts:replace(file,'appliance/maxkb-extension/'+file.relative_to(ROOT/'extensions/maxkb-demo').as_posix())
replace(ROOT/'docs/application-center-20261126.md','APPLICATION-CENTER.md')
images=json.loads((new/'appliance/images.json').read_text('utf8'));updates=[]
for i,entry in enumerate(images):
 if entry['source']=='work-appliance-superset:6.1.0' or entry['source'].startswith('work-maxkb-demo:'):
  source='work-maxkb-demo:2026.11.26.3' if entry['source'].startswith('work-maxkb-demo:') else entry['source'];info=json.loads(subprocess.check_output(['docker','image','inspect',source]))[0];tag='work-offline/component-'+str(i)+':'+version;subprocess.run(['docker','tag',source,tag],check=True);entry.update(source=source,tag=tag,id=info['Id'],bytes=info['Size']);updates.append(tag)
(new/'appliance/images.json').write_text(json.dumps(images,indent=2),'utf8');subprocess.run(['docker','save','-o',str(new/'image-updates.tar'),*updates],check=True)
m=json.loads((new/'release.json').read_text('utf8'));m['version']=version;m['builtAt']=datetime.datetime.now(datetime.timezone.utc).isoformat();m['appliance']['images']=images
source=(ROOT/'deploy/mysql/95-work-application-center.sql').read_text('utf8').replace('\r\n','\n');(new/'migrations/95-work-application-center.sql').write_text(source,'utf8',newline='\n');m['migrations'].append({'name':'95-work-application-center.sql','policy':'common','sourceSha256':digest(source),'sha256':digest(source)})
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for chunk in iter(lambda:f.read(4*1024*1024),b''):h.update(chunk)
 return h.hexdigest()
prior=json.loads((old/'release.json').read_text('utf8'));hashes={}
for p in new.rglob('*'):
 if not p.is_file() or p.name=='release.json' or '__pycache__' in p.parts or p.suffix=='.pyc':continue
 relative=p.relative_to(new).as_posix();original=old/relative
 hashes[relative]=prior['files'][relative] if relative in prior['files'] and original.exists() and os.path.samefile(p,original) else sha(p)
m['files']=hashes;(new/'release.json').write_text(json.dumps(m,ensure_ascii=False,indent=2),'utf8');print('Employee portal release sealed',version,flush=True)
