"""Fetch the published BF16 Ollama bundle on the host; verify every SHA-256 before use."""
import hashlib
import json
import os
import subprocess
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT/'.runtime/ocr/models'
SOURCE = 'https://registry.ollama.ai/v2/longwayxu/xiaomi-ocr-0'

def checksum(path):
    h = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(8*1024*1024), b''): h.update(chunk)
    return h.hexdigest()

def main():
    raw = subprocess.check_output(['curl.exe', '-fsSL', '--connect-timeout', '10', '--max-time', '40', SOURCE+'/manifests/bf16'])
    manifest = json.loads(raw)
    locked=json.loads((ROOT/'deploy/ocr/source-lock.json').read_text('utf8'))
    expected={locked['textSha256'],locked['visionSha256']}
    actual={layer['digest'].split(':',1)[1] for layer in manifest['layers'] if layer['mediaType'] in {'application/vnd.ollama.image.model','application/vnd.ollama.image.projector'}}
    if actual!=expected:raise RuntimeError('Published model tag changed from the reviewed checkpoint; review source-lock before upgrading.')
    (DEST/'blobs').mkdir(parents=True, exist_ok=True)
    def download(layer):
        digest = layer['digest'].split(':',1)[1]
        if len(digest) != 64 or not all(c in '0123456789abcdef' for c in digest): raise ValueError('Invalid layer digest')
        target = DEST/'blobs'/('sha256-'+digest)
        if target.exists() and target.stat().st_size == layer['size'] and checksum(target) == digest:
            print('Verified cached layer', digest[:12], flush=True); return
        partial = target.with_suffix('.partial')
        print('Downloading layer', digest[:12], layer['size'], 'bytes', flush=True)
        args=['curl.exe','-fL','--retry','2','--connect-timeout','10','--max-time','180','--continue-at','-']
        if os.environ.get('MODEL_FETCH_PROXY'):args+=['--proxy',os.environ['MODEL_FETCH_PROXY']]
        if layer['size']>64*1024*1024:
            part_size=8*1024*1024
            pieces=[(i,start,min(start+part_size,layer['size'])-1) for i,start in enumerate(range(0,layer['size'],part_size))]
            def piece(spec):
                i,start,end=spec;part=target.with_suffix('.part-'+str(i))
                if not part.exists() or part.stat().st_size!=end-start+1:
                    command=[x for x in args if x not in ['--continue-at','-']]+['--range',f'{start}-{end}','--output',str(part),SOURCE+'/blobs/'+layer['digest']]
                    subprocess.run(command,check=True,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
                if part.stat().st_size!=end-start+1:raise RuntimeError('Incomplete ranged model download')
                if i%20==0:print('Downloaded model chunk',i+1,'/',len(pieces),flush=True)
                return part
            with ThreadPoolExecutor(max_workers=4) as executor:parts=list(executor.map(piece,pieces))
            with partial.open('wb') as output:
                for p in parts:
                    with p.open('rb') as source:
                        for block in iter(lambda:source.read(8*1024*1024),b''):output.write(block)
        else:
            subprocess.run(args+['--output',str(partial),SOURCE+'/blobs/'+layer['digest']],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
        if partial.stat().st_size != layer['size'] or checksum(partial) != digest: raise RuntimeError('Checkpoint SHA-256 mismatch')
        partial.replace(target)
        print('Verified layer', digest[:12], flush=True)
    with ThreadPoolExecutor(max_workers=2) as pool: list(pool.map(download, manifest['layers']+[manifest['config']]))
    path = DEST/'manifests/registry.ollama.ai/longwayxu/xiaomi-ocr-0/bf16'
    path.parent.mkdir(parents=True,exist_ok=True); path.write_bytes(raw)
    (ROOT/'.runtime/ocr/model-manifest.json').write_text(json.dumps({'source':SOURCE+'/manifests/bf16','manifest':manifest}, indent=2),'utf8')
    print('Xiaomi OCR BF16 bundle verified and installed; no inference has been claimed yet.')

if __name__ == '__main__': main()
