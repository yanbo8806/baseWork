"""Capture only safety-screen edits after the platform, telecom and deployment layers."""
from pathlib import Path
import shutil
import subprocess
import tempfile

ROOT=Path(__file__).resolve().parents[1]
if (ROOT/'patches/government-screen-frontend.patch').exists():
 raise RuntimeError('Government is a later source layer; use package-government-sources.py to preserve the safety baseline.')
baseline=ROOT/'.runtime/safety-screens/baseline'
work='yudao-server/src/main/java/cn/iocoder/yudao/server/work/'
tasks=[('frontend',ROOT/'app/yudao-ui-admin-vue3',[
 'src/views/report/safety','src/views/report/fire','src/views/report/geology','src/views/screen/instances/SafetyDataEditor.vue','public/safety-screen'
]),('backend',ROOT/'app/yudao',[
 work+'WorkScreenSafetyStore.java','yudao-server/src/main/resources/work-safety-products.json',
 'yudao-server/src/test/java/cn/iocoder/yudao/server/work/WorkScreenSafetyStoreTest.java','yudao-server/src/test/resources/safety'
])]
for name,source,additions in tasks:
 with tempfile.TemporaryDirectory(prefix='safety-package-',dir=ROOT/'.runtime/safety-screens') as temporary:
  folder=Path(temporary).resolve();assert folder.is_relative_to((ROOT/'.runtime/safety-screens').resolve())
  before,after=folder/'before',folder/'after';before.mkdir();after.mkdir()
  files={p.relative_to(baseline/name).as_posix() for p in (baseline/name).rglob('*') if p.is_file()}
  for relative in files:
   destination=before/relative;destination.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(baseline/name/relative,destination)
  for item in additions:
   target=source/item
   if target.is_file(): files.add(item)
   elif target.is_dir(): files.update(p.relative_to(source).as_posix() for p in target.rglob('*') if p.is_file())
   else: raise RuntimeError('Missing safety source: '+item)
  for relative in sorted(files):
   destination=after/relative;destination.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(source/relative,destination)
  result=subprocess.run(['git','-c','core.autocrlf=false','diff','--no-index','--binary','--src-prefix=a/','--dst-prefix=b/','before','after'],cwd=folder,capture_output=True)
  if result.returncode not in [0,1]: raise RuntimeError('Could not generate safety patch')
  content=result.stdout.replace(b'a/before/',b'a/').replace(b'b/after/',b'b/').replace(b'a/after/',b'a/').replace(b'b/before/',b'b/')
  patch=ROOT/'patches'/('safety-screen-'+name+'.patch');patch.write_bytes(content)
  subprocess.run(['git','apply','--reverse','--check',str(patch)],cwd=source,check=True,capture_output=True)
  print(name+': isolated safety patch verified; '+str(len(files))+' files')
