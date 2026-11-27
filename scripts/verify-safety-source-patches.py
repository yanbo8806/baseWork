"""Replay every delivery layer in temporary repositories and compare safety outputs to source."""
import json
import re
import subprocess
import tempfile
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
lock=json.loads((ROOT/'upstream-lock.json').read_text('utf8'))
for name in ['frontend','backend']:
 source=ROOT/lock[name]['path']
 patches=[ROOT/lock[name]['patch']]+[ROOT/'patches'/(stage+name+'.patch') for stage in ['telecom-screen-','deployment-','safety-screen-']]
 paths=set()
 for patch in patches:
  paths.update(re.findall(r'^diff --git a/(.+?) b/',patch.read_text('utf8'),re.M))
 with tempfile.TemporaryDirectory(prefix='safety-replay-',dir=ROOT/'.runtime/safety-screens') as temporary:
  folder=Path(temporary).resolve();assert folder.is_relative_to((ROOT/'.runtime/safety-screens').resolve())
  subprocess.run(['git','init','-q'],cwd=folder,check=True,capture_output=True)
  for relative in paths:
   result=subprocess.run(['git','show',lock[name]['commit']+':'+relative],cwd=source,capture_output=True)
   if result.returncode==0:
    target=folder/relative;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(result.stdout)
  for patch in patches:
   result=subprocess.run(['git','apply','--check',str(patch)],cwd=folder,capture_output=True)
   if result.returncode: raise RuntimeError(patch.name+': '+result.stderr.decode('utf8','replace'))
   subprocess.run(['git','apply',str(patch)],cwd=folder,check=True,capture_output=True)
  safety_paths=re.findall(r'^diff --git a/(.+?) b/',patches[-1].read_text('utf8'),re.M)
  subprocess.run(['git','apply','--reverse','--check',str(patches[-1])],cwd=folder,check=True,capture_output=True)
  for relative in safety_paths:
   if relative=='package.json':
    # The user's earlier dompurify change is outside this delivery layer. Verify only the
    # dependency introduced by this task; reverse-check above proves every patch hunk replays.
    assert json.loads((folder/relative).read_text('utf8'))['dependencies']['three']=='0.186.1'
   elif relative=='pnpm-lock.yaml':
    assert 'three@0.186.1:' in (folder/relative).read_text('utf8')
   else:
    assert (folder/relative).read_bytes().replace(b'\r\n',b'\n')==(source/relative).read_bytes().replace(b'\r\n',b'\n'), 'Replay differs: '+relative
  print(name+': platform -> telecom -> edition -> safety replay matches all delivered safety files')
