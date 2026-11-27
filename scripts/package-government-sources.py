"""Capture government and shared screen fixes after the existing safety layer."""
from pathlib import Path
import argparse
import json
import shutil
import subprocess
import tempfile
ROOT=Path(__file__).resolve().parents[1]
baseline=ROOT/'.runtime/government-screen/baseline'
parser=argparse.ArgumentParser()
parser.add_argument('--target', choices=['frontend','backend','both'], default='both')
args=parser.parse_args()
shared_frontend=[
 'src/api/work/screens.ts',
 'src/views/report/telecom/index.vue',
 'src/views/report/telecom/model.mjs',
 'src/views/report/safety/FireDashboard.vue',
 'src/views/report/safety/GeologyDashboard.vue',
 'src/views/report/safety/charts.mjs',
 'src/views/screen/instances/index.vue',
 'src/views/screen/instances/DataEditor.vue'
]
tasks=[('frontend','app/yudao-ui-admin-vue3',['src/views/report/government','public/government-screen']),
       ('backend','app/yudao',['yudao-server/src/test/java/cn/iocoder/yudao/server/work/WorkGovernmentAccessTest.java','yudao-server/src/test/resources/safety/government-v1.json'])]
for name,source,additions in tasks:
 if args.target!='both' and name!=args.target:continue
 source=ROOT/source
 with tempfile.TemporaryDirectory(prefix='government-package-',dir=ROOT/'.runtime/government-screen') as temporary:
  folder=Path(temporary).resolve();assert folder.is_relative_to((ROOT/'.runtime/government-screen').resolve())
  before,after=folder/'before',folder/'after';before.mkdir();after.mkdir()
  files={p.relative_to(baseline/name).as_posix() for p in (baseline/name).rglob('*') if p.is_file()}
  # Reconstruct exact pre-government content for the explicit shared-file allowlist.
  # Never fold unrelated dirty files, including dependency changes, into this layer.
  if name=='frontend':
   lock=json.loads((ROOT/'upstream-lock.json').read_text('utf8'))['frontend']
   subprocess.run(['git','init','-q'],cwd=before,check=True,capture_output=True)
   for relative in shared_frontend:
    original=subprocess.run(['git','show',lock['commit']+':'+relative],cwd=source,capture_output=True)
    if original.returncode==0:
     dest=before/relative;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(original.stdout)
   filters=['--include='+relative for relative in shared_frontend]
   layers=[ROOT/lock['patch']]+[ROOT/'patches'/(stage+'frontend.patch') for stage in ['telecom-screen-','deployment-','safety-screen-']]
   for layer in layers:
    subprocess.run(['git','apply','--allow-empty',*filters,str(layer)],cwd=before,check=True,capture_output=True)
   for relative in shared_frontend:
    if not (before/relative).is_file():raise RuntimeError('Missing reconstructed screen baseline: '+relative)
   files.update(shared_frontend)
   metadata=(before/'.git').resolve()
   assert metadata.parent==before.resolve() and metadata.is_relative_to(folder)
   shutil.rmtree(metadata)
  for relative in files:
   original=baseline/name/relative
   if original.is_file():
    dest=before/relative;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(original,dest)
  for item in additions:
   path=source/item
   if path.is_file():files.add(item)
   elif path.is_dir():files.update(p.relative_to(source).as_posix() for p in path.rglob('*') if p.is_file())
   else:raise RuntimeError('Missing government source: '+item)
  for relative in sorted(files):
   dest=after/relative;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(source/relative,dest)
  result=subprocess.run(['git','-c','core.autocrlf=false','diff','--no-index','--binary','--src-prefix=a/','--dst-prefix=b/','before','after'],cwd=folder,capture_output=True)
  if result.returncode not in [0,1]:raise RuntimeError('Government patch generation failed')
  content=result.stdout.replace(b'a/before/',b'a/').replace(b'b/after/',b'b/').replace(b'a/after/',b'a/').replace(b'b/before/',b'b/')
  candidate=folder/'candidate.patch';candidate.write_bytes(content)
  subprocess.run(['git','apply','--reverse','--check',str(candidate)],cwd=source,check=True,capture_output=True)
  patch=ROOT/'patches'/('government-screen-'+name+'.patch');patch.write_bytes(content)
  print(name+': government and scoped shared-screen patch verified; '+str(len(files))+' files')
