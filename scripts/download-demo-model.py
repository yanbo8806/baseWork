"""Download the public GGUF from the verified model manifest, validating SHA-256."""
from pathlib import Path
import hashlib,json,os,time,urllib.request
from concurrent.futures import ThreadPoolExecutor

ROOT=Path(__file__).resolve().parents[1]
DEST=ROOT/'.runtime/models'
DEST.mkdir(parents=True,exist_ok=True)
PROXY=os.environ.get('MODEL_FETCH_PROXY','http://127.0.0.1:61500')
def opener(): return urllib.request.build_opener(urllib.request.ProxyHandler({'http':PROXY,'https':PROXY}))
manifest_url='https://registry.ollama.ai/v2/library/qwen3/manifests/4b-instruct-2507-q4_K_M'
layer={'digest':'sha256:85e4a5b7b8ef0e48af0e8658f5aaab9c2324c76c1641493f4d1e25fce54b18b9','size':2497280480}
digest=layer['digest'].split(':')[1]
target=DEST/'qwen3-4b-instruct-q4km.gguf'
def checksum(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  while chunk:=f.read(8*1024*1024):h.update(chunk)
 return h.hexdigest()
if target.exists() and target.stat().st_size==layer['size'] and checksum(target)==digest:
 print('Verified model already present',flush=True)
 raise SystemExit()
url='https://registry.ollama.ai/v2/library/qwen3/blobs/'+layer['digest']
# Obtain the public redirected object URL once; range requests fetch independent chunks.
total=layer['size']; chunk_size=4*1024*1024
parts=[(n,start,min(start+chunk_size,total)-1) for n,start in enumerate(range(0,total,chunk_size))]
def fetch(part):
 n,start,end=part;p=DEST/f'qwen4m.part-{n:04}'
 if p.exists() and p.stat().st_size==end-start+1:return p
 for attempt in range(4):
  try:
   req=urllib.request.Request(url,headers={'Range':f'bytes={start}-{end}'})
   with opener().open(req,timeout=90) as response:
    if response.status!=206:raise RuntimeError('Range request not supported')
    with p.open('wb') as f:
     while block:=response.read(1024*1024):f.write(block)
   if p.stat().st_size!=end-start+1:raise RuntimeError('Incomplete chunk')
   if (n+1)%20==0 or n+1==len(parts): print(f'Model download: chunk {n+1}/{len(parts)} complete',flush=True)
   return p
  except Exception:
   if attempt==3:raise
   time.sleep(2*(attempt+1))
with ThreadPoolExecutor(max_workers=6) as executor:
 files=list(executor.map(fetch,parts))
temporary=target.with_suffix('.download')
with temporary.open('wb') as out:
 for p in files:
  with p.open('rb') as f:
   while block:=f.read(8*1024*1024):out.write(block)
if checksum(temporary)!=digest:raise RuntimeError('Model checksum mismatch')
temporary.replace(target)
for p in files:p.unlink()
(DEST/'model-manifest.json').write_text(json.dumps({'source':manifest_url,'sha256':digest,'size':total},indent=2),encoding='utf8')
print('Model ready, SHA-256 verified:',target,flush=True)
