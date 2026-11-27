"""Build a new immutable incremental offline bundle; large unchanged artifacts are hardlinked."""
from pathlib import Path
import json,shutil,os,hashlib,datetime,subprocess
from work_api import ROOT
from standalone_sql import digest
old=ROOT/'deliverables/work-appliance-2026.11.25.5';new=ROOT/'deliverables/work-appliance-2026.11.25.6';assert not new.exists()
def copy(src,dst):
 if Path(src).stat().st_size>20*1024*1024:os.link(src,dst)
 else:shutil.copyfile(src,dst)
def ignored(folder,names):
 result=[n for n in names if n=='__pycache__' or n.endswith('.pyc')]
 if Path(folder)==old:result+=['web','image-updates.tar']
 return result
shutil.copytree(old,new,copy_function=copy,ignore=ignored)
def replace(source,relative):
 target=new/relative;target.parent.mkdir(parents=True,exist_ok=True)
 if target.exists():target.unlink()
 shutil.copyfile(source,target)
replace(ROOT/'app/yudao/yudao-server/target/yudao-server.jar','api/app.jar')
shutil.copytree(ROOT/'.runtime/appliance/web-business-dist',new/'web')
replace(ROOT/'scripts/install-appliance.py','install-appliance.py');replace(ROOT/'scripts/manage-standalone.py','manage.py')
for path in (ROOT/'deploy/appliance').glob('*'):
 if path.is_file():replace(path,'appliance/configuration/'+path.name)
shutil.copytree(ROOT/'extensions/maxkb-demo',new/'appliance/maxkb-extension',ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
replace(ROOT/'docs/maxkb-demo-delivery.md','appliance/MAXKB-NOTICE.md')
for file in ['LICENSE','NOTICE']:
 r=subprocess.run(['docker','exec','work-maxkb-demo-integrated-1','cat','/opt/maxkb-app/'+file],capture_output=True)
 if r.returncode==0:(new/'licenses'/('maxkb-'+file)).write_bytes(r.stdout)
images=json.loads((old/'appliance/images.json').read_text('utf8'))
updates=[]
for source,index in [('work-appliance-superset:6.1.0',5),('work-maxkb-demo:2026.11.25.6',7)]:
 image=json.loads(subprocess.check_output(['docker','image','inspect',source]))[0];tag='work-offline/component-'+str(index)+':2026.11.25.6';subprocess.run(['docker','tag',source,tag],check=True);entry={'source':source,'tag':tag,'id':image['Id'],'bytes':image['Size']}
 if index<len(images):images[index]=entry
 else:images.append(entry)
 updates.append(tag)
(new/'appliance/images.json').write_text(json.dumps(images,indent=2),'utf8')
subprocess.run(['docker','save','-o',str(new/'image-updates.tar'),*updates],check=True)
m=json.loads((new/'release.json').read_text('utf8'));m['version']='2026.11.25.6';m['builtAt']=datetime.datetime.now(datetime.timezone.utc).isoformat();m['appliance']['images']=images;m['appliance']['maxkb']='Dedicated tenant engine, business callback, shared knowledge, SSO'
source=(ROOT/'deploy/mysql/93-workspace-business-checks.sql').read_text('utf8').replace('\r\n','\n');(new/'migrations/93-workspace-business-checks.sql').write_text(source,'utf8',newline='\n');m['migrations'].append({'name':'93-workspace-business-checks.sql','policy':'common','sourceSha256':digest(source),'sha256':digest(source)})
(new/'INSTALL.txt').write_text('Work 开发与数据分析一体机\n安装：python install-appliance.py install --instance 客户目录 --company 企业名称 --port 8180\n默认完全离线：Work、AMIS、数据库管理、BI、MaxKB、对话和向量模型均已包含。\nAI设计器默认使用主端口加1；统一账号登录，业务接口经过授权核对。\n升级现有实例须使用受控升级流程，不可重新安装覆盖客户数据。\n','utf8')
def sha(path):
 h=hashlib.sha256()
 with path.open('rb') as f:
  for chunk in iter(lambda:f.read(1024*1024),b''):h.update(chunk)
 return h.hexdigest()
m['files']={p.relative_to(new).as_posix():sha(p) for p in new.rglob('*') if p.is_file() and p.name!='release.json' and '__pycache__' not in p.parts and p.suffix!='.pyc'};(new/'release.json').write_text(json.dumps(m,ensure_ascii=False,indent=2),'utf8');print('New release prepared:',new,flush=True)
