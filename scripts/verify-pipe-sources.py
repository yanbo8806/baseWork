"""Reconstruct only touched paths from pinned upstream plus ordered source layers."""
from pathlib import Path
import json
import subprocess
import tempfile
import hashlib

ROOT=Path(__file__).resolve().parents[1]
(ROOT/'.runtime/pipe-erp').mkdir(parents=True,exist_ok=True)
lock=json.loads((ROOT/'upstream-lock.json').read_text('utf8'))
for name,checkout in [('backend','app/yudao'),('frontend','app/yudao-ui-admin-vue3')]:
    patch=ROOT/'patches'/('pipe-erp-'+name+'.patch')
    import re
    files=[line[6:] for line in patch.read_text('utf8').splitlines() if line.startswith('+++ b/')]
    assert files and all('..' not in Path(f).parts for f in files)
    with tempfile.TemporaryDirectory(prefix='pipe-reconstruct-',dir=ROOT/'.runtime/pipe-erp') as temporary:
        folder=Path(temporary).resolve();subprocess.run(['git','init','-q'],cwd=folder,check=True)
        for relative in files:
            result=subprocess.run(['git','show',lock[name]['commit']+':'+relative],cwd=ROOT/checkout,capture_output=True)
            if result.returncode==0:
                target=folder/relative;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(result.stdout)
        filters=['--include='+relative for relative in files]
        layers=[ROOT/lock[name]['patch']]+[ROOT/'patches'/(prefix+name+'.patch') for prefix in ['telecom-screen-','deployment-','safety-screen-','government-screen-','pipe-erp-']]
        for layer in layers:
            result=subprocess.run(['git','apply','--allow-empty',*filters,str(layer)],cwd=folder,capture_output=True)
            if result.returncode:raise RuntimeError('Source layer conflict: '+layer.name+' '+result.stderr.decode('utf8',errors='replace'))
        for relative in files:
            rebuilt=(folder/relative).read_bytes().replace(bytes([13,10]),bytes([10]))
            current=(ROOT/checkout/relative).read_bytes().replace(bytes([13,10]),bytes([10]))
            if hashlib.sha256(rebuilt).digest()!=hashlib.sha256(current).digest():raise RuntimeError('Reconstructed source differs: '+relative)
        print(name+': '+str(len(files))+' pipe files reproduced from pinned sources and patches')
