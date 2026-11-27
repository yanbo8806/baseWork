"""Create a standalone offline product bundle; no current accounts, cookies or customer data."""
from pathlib import Path
import argparse,shutil,json,subprocess,hashlib
import importlib.util
spec=importlib.util.spec_from_file_location('work_package_release',Path(__file__).with_name('package-release.py'));module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);package,ROOT=module.package,module.ROOT
parser=argparse.ArgumentParser();parser.add_argument('--output',required=True);parser.add_argument('--version',required=True);parser.add_argument('--skip-images',action='store_true');parser.add_argument('--frontend',default='.runtime/appliance/web-business-work-dist');args=parser.parse_args()
destination=Path(args.output).resolve();package(args.version,destination,ROOT/args.frontend,True)
def copy(source,target):
 out=destination/target;out.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(ROOT/source,out)
shutil.copytree(ROOT/'extensions/appliance-ui/dist',destination/'static/builder')
shutil.copytree(ROOT/'extensions/appliance-resources',destination/'appliance/resources')
shutil.copytree(ROOT/'deploy/appliance',destination/'appliance/configuration',ignore=shutil.ignore_patterns('__pycache__'))
shutil.copytree(ROOT/'extensions/maxkb-demo',destination/'appliance/maxkb-extension',ignore=shutil.ignore_patterns('__pycache__'))
copy('docs/maxkb-demo-delivery.md','appliance/MAXKB-NOTICE.md')
copy('extensions/appliance-ui/licenses.json','licenses/amis-dependencies.json')
copy('scripts/install-appliance.py','install-appliance.py')
copy('scripts/configure-appliance-database.py','appliance/configure-database-reference.py')
copy('docs/customer-appliance-plan-20261125.md','APPLIANCE-PLAN.md')
# Extend the existing standalone gateway with the exact same Work-authenticated tool locations.
full=(ROOT/'deploy/nginx/full.conf').read_text('utf8');locations=full[full.index('    location /workspace/builder/'):full.index('    # Only the allowed camera')]
locations=locations.replace('/work-builder/','/work-static/builder/')
nginx=(destination/'nginx.conf').read_text('utf8').replace('    location /admin-api/',locations+'    location /admin-api/',1)
(destination/'nginx.conf').write_text(nginx,'utf8')
# Upstream server defaults contain only variable placeholders, no live workspace credentials.
raw=subprocess.check_output(['docker','run','--rm','--network','none','--entrypoint','cat','work-appliance-database:26.2.5','/opt/cloudbeaver/conf/cloudbeaver.conf']).decode('utf8')
(destination/'appliance/cloudbeaver-default.conf').write_text(raw,'utf8')
model=ROOT/'.runtime/models/qwen3-4b-instruct-q4km.gguf';(destination/'models').mkdir();shutil.copyfile(model,destination/'models'/model.name)
copy('.runtime/models/model-manifest.json','models/model-manifest.json')
refs=['mysql:8.0@sha256:7dcddc01f13bab2f15cde676d44d01f61fc9f99fe7785e86196dfc07d358ae2b','redis:6.2@sha256:e7b96daa9a182b0a2639253fdab98244190ec2dca8a41da3fb31a147ef71a870','nginx:alpine@sha256:df221db836e1754089190208cee7eeda94f233197056426eda74a43ab1abeac2','eclipse-temurin:17-jre@sha256:4faa9eaf440514dd4f7ef71fecb92526e13679aea039bed5d2fc98e885c60dee','ghcr.io/ggml-org/llama.cpp:server@sha256:b32890309c1a33a534a01b0b461e953dc2c5a6bac20213abcf48e22847a19c85','work-appliance-superset:6.1.0','work-appliance-database:26.2.5','work-maxkb-demo:2026.11.26.3']
images=[]
for i,ref in enumerate(refs):
 image=json.loads(subprocess.check_output(['docker','image','inspect',ref]))[0];tag='work-offline/component-'+str(i)+':'+args.version
 subprocess.run(['docker','tag',ref,tag],check=True);images.append({'source':ref,'tag':tag,'id':image['Id'],'bytes':image['Size']})
if not args.skip_images:
 subprocess.run(['docker','save','-o',str(destination/'images.tar'),*[i['tag'] for i in images]],check=True)
# Tags explicitly mapped by installer avoid Docker digest lookup/pulls on a clean offline host.
(destination/'appliance/images.json').write_text(json.dumps(images,indent=2),'utf8')
compose=(destination/'compose.yaml').read_text('utf8')
for image in images:compose=compose.replace(image['source'],image['tag'])
compose+='\nnetworks:\n  default:\n    internal: true\n'
compose=compose.replace('  web:\n','  web:\n    networks: [default, edge]\n',1)
compose+='  edge: {}\n'
(destination/'compose.yaml').write_text(compose,'utf8')
(destination/'INSTALL.txt').write_text('Work 开发与数据分析一体机离线包\n前置：Docker Engine + Compose、Python 3.10+，无需 Java/Node/pip。\n安装：python install-appliance.py install --instance /客户目录 --company 企业名称 --port 8180\n安装会生成专属密码、数据库和工具工作区，拒绝覆盖既有目录。\n启动：python install-appliance.py start --instance /客户目录\n登录凭据保存在客户目录 bootstrap-admin.json，安装完成后修改密码。\n此包包含 Work 应用、AMIS、数据库工作台、BI、MaxKB AI工作台、对话及向量模型和字体；AI设计器使用主端口加1，可在客户配置中调整。\n','utf8')
def digest(p):
 h=hashlib.sha256()
 with p.open('rb') as stream:
  for chunk in iter(lambda:stream.read(1024*1024),b''):h.update(chunk)
 return h.hexdigest()
manifest=json.loads((destination/'release.json').read_text('utf8'));manifest['appliance']={'offline':not args.skip_images,'model':'qwen3-work 4B demonstration','toolTenant':'fixed installation tenant','images':images};manifest['files']={p.relative_to(destination).as_posix():digest(p) for p in destination.rglob('*') if p.is_file() and p.name!='release.json' and '__pycache__' not in p.parts and p.suffix!='.pyc'}
(destination/'release.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),'utf8');print('Offline appliance bundle completed:',destination)
