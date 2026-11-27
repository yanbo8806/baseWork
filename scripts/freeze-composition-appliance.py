"""Seal a new offline release, preserving every previous release and user database."""
from pathlib import Path
import json,shutil,os,hashlib,datetime,subprocess
from work_api import ROOT
from standalone_sql import digest
old=ROOT/'deliverables/work-appliance-2026.11.25.8';new=ROOT/'deliverables/work-appliance-2026.11.25.9';assert not new.exists()
frontend=ROOT/'.runtime/appliance/web-composition-final-dist';assert (frontend/'index.html').exists()
for p in (frontend/'assets').glob('*.js'):
 if 'http://localhost:48080/admin-api' in p.read_text('utf8'):raise RuntimeError('Frontend must use Work mode and same-origin APIs')
def copy(src,dst):
 if Path(src).stat().st_size>20*1024*1024:os.link(src,dst)
 else:shutil.copyfile(src,dst)
shutil.copytree(old,new,copy_function=copy,ignore=lambda folder,names:[n for n in names if n=='__pycache__' or n.endswith('.pyc') or Path(folder)==old and n in ('web','image-updates.tar')])
def replace(source,relative):
 target=new/relative;target.parent.mkdir(parents=True,exist_ok=True)
 if target.exists():target.unlink()
 shutil.copyfile(source,target)
replace(ROOT/'app/yudao/yudao-server/target/yudao-server.jar','api/app.jar');shutil.copytree(frontend,new/'web')
replace(ROOT/'scripts/install-appliance.py','install-appliance.py')
for file in (ROOT/'deploy/appliance').glob('*'):
 if file.is_file():replace(file,'appliance/configuration/'+file.name)
for prefix in ['appliance','maxkb','lowcode']:
 for suffix in ['backend','frontend']:replace(ROOT/('patches/'+prefix+'-'+suffix+'.patch'),'appliance/source-patches/'+prefix+'-'+suffix+'.patch')
gateway=(new/'nginx.conf').read_text('utf8');gateway=gateway.replace('auth_request_set $workspace_bi_role $upstream_http_x_work_bi_role;','auth_request_set $workspace_bi_role $upstream_http_x_work_bi_role;\n        auth_request_set $workspace_data_scope $upstream_http_x_work_data_scope;');gateway=gateway.replace('proxy_set_header X-Work-Bi-Role $workspace_bi_role;','proxy_set_header X-Work-Bi-Role $workspace_bi_role;\n        proxy_set_header X-Work-Data-Scope $workspace_data_scope;');(new/'nginx.conf').write_text(gateway,'utf8')
images=json.loads((new/'appliance/images.json').read_text('utf8'));updates=[]
for i,entry in enumerate(images):
 if entry['source']=='work-appliance-superset:6.1.0':
  info=json.loads(subprocess.check_output(['docker','image','inspect',entry['source']]))[0];tag='work-offline/component-'+str(i)+':2026.11.25.9';subprocess.run(['docker','tag',entry['source'],tag],check=True);entry.update(tag=tag,id=info['Id'],bytes=info['Size']);updates.append(tag)
 elif entry['source'].startswith('work-maxkb-demo:'):updates.append(entry['tag'])
(new/'appliance/images.json').write_text(json.dumps(images,indent=2),'utf8');subprocess.run(['docker','save','-o',str(new/'image-updates.tar'),*updates],check=True)
m=json.loads((new/'release.json').read_text('utf8'));m['version']='2026.11.25.9';m['builtAt']=datetime.datetime.now(datetime.timezone.utc).isoformat();m['appliance']['images']=images
source=(ROOT/'deploy/mysql/94-workspace-composition.sql').read_text('utf8').replace('\r\n','\n');(new/'migrations/94-workspace-composition.sql').write_text(source,'utf8',newline='\n');m['migrations'].append({'name':'94-workspace-composition.sql','policy':'common','sourceSha256':digest(source),'sha256':digest(source)})
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for chunk in iter(lambda:f.read(4*1024*1024),b''):h.update(chunk)
 return h.hexdigest()
# Reuse hashes only for byte-identical hardlinks/copies; changed paths always recompute.
prior=json.loads((old/'release.json').read_text('utf8'));hashes={}
for p in new.rglob('*'):
 if not p.is_file() or p.name=='release.json' or '__pycache__' in p.parts or p.suffix=='.pyc':continue
 relative=p.relative_to(new).as_posix();original=old/relative
 hashes[relative]=prior['files'][relative] if relative in prior['files'] and original.exists() and os.path.samefile(p,original) else sha(p)
m['files']=hashes;(new/'release.json').write_text(json.dumps(m,ensure_ascii=False,indent=2),'utf8');print('Composition offline release sealed',new,flush=True)
