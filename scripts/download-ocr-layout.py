"""Download pinned PP-DocLayoutV3 into project-owned cache with source hashes recorded."""
import hashlib
import json
import os
import subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
REVISION='241f8bdfc77a7c7bee915a5057aaee58c235a8d3'
DEST=ROOT/'.runtime/ocr/cache/PP-DocLayoutV3'
HASHES={'inference.json':'2b68367c5b312a03de5a6e1642c597c8f95165a7e40cd59c6700cf4a5042f4fd','inference.pdiparams':'70bd316b0582769ec968829fd1feb1a6a58b7c941b938327e551b6b12b45c137','inference.yml':'506fcfac13b3b546ae40d7886b44126420f392adb694e3f8bb6a6286a1f90fdc','README.md':'08b60d8d7a14ddfbe29bcef9e2c2c75bf012bb0412f4e41a2bdfe5687a741dc7'}
def main():
    DEST.mkdir(parents=True,exist_ok=True)
    records=[]
    for name in ['inference.json','inference.pdiparams','inference.yml','README.md']:
        target=DEST/name;url=f'https://huggingface.co/PaddlePaddle/PP-DocLayoutV3/resolve/{REVISION}/{name}'
        if not target.exists():
            part=target.with_suffix(target.suffix+'.partial')
            command=['curl.exe','-fL','--retry','2','--connect-timeout','10','--max-time','600','--output',str(part),url]
            if os.environ.get('MODEL_FETCH_PROXY'):command[1:1]=['--proxy',os.environ['MODEL_FETCH_PROXY']]
            subprocess.run(command,check=True,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
            if hashlib.sha256(part.read_bytes()).hexdigest()!=HASHES[name]:raise RuntimeError('Layout checkpoint hash mismatch: '+name)
            part.replace(target)
        if hashlib.sha256(target.read_bytes()).hexdigest()!=HASHES[name]:raise RuntimeError('Cached layout checkpoint hash mismatch: '+name)
        records.append({'file':name,'url':url,'size':target.stat().st_size,'sha256':hashlib.sha256(target.read_bytes()).hexdigest()})
        print('Layout asset ready:',name,target.stat().st_size,flush=True)
    (DEST/'source-manifest.json').write_text(json.dumps(records,indent=2),'utf8')
if __name__=='__main__':main()
