"""Fetch the pinned MIT BGE-M3 embedding GGUF with resumable chunks and SHA256 verification."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import hashlib, os, subprocess

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / '.runtime/models'
DEST.mkdir(parents=True, exist_ok=True)
DIGEST = 'daec91ffb5dd0c27411bd71f29932917c49cf529a641d0168496c3a501e3062c'
SIZE = 1157671200
TARGET = DEST / 'bge-m3-f16.gguf'
URL = 'https://registry.ollama.ai/v2/library/bge-m3/blobs/sha256:' + DIGEST
PROXY = os.environ.get('MODEL_FETCH_PROXY', 'http://127.0.0.1:61500')

def checksum(path):
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        while chunk := stream.read(8*1024*1024): digest.update(chunk)
    return digest.hexdigest()

if TARGET.exists() and TARGET.stat().st_size == SIZE and checksum(TARGET) == DIGEST:
    print('Verified BGE-M3 already present', flush=True)
    raise SystemExit()

def fetch(part):
    number, start, end = part
    path = DEST / f'bge-m3.part-{number:04}'
    if path.exists() and path.stat().st_size == end - start + 1: return path
    subprocess.run(['curl.exe' if os.name == 'nt' else 'curl', '--proxy', PROXY, '-fLsS', '--retry', '4',
                    '--max-time', '180', '--range', f'{start}-{end}', URL, '-o', str(path)], check=True)
    if path.stat().st_size != end - start + 1: raise RuntimeError('Embedding chunk incomplete')
    if number % 30 == 0: print(f'BGE-M3 chunk {number} fetched', flush=True)
    return path

chunk_size = 4*1024*1024
parts = [(n, start, min(start+chunk_size,SIZE)-1) for n,start in enumerate(range(0,SIZE,chunk_size))]
with ThreadPoolExecutor(max_workers=6) as executor: files = list(executor.map(fetch,parts))
temporary = TARGET.with_suffix('.download')
with temporary.open('wb') as out:
    for path in files:
        with path.open('rb') as stream:
            while chunk := stream.read(8*1024*1024): out.write(chunk)
if checksum(temporary) != DIGEST: raise RuntimeError('BGE-M3 SHA256 mismatch')
temporary.replace(TARGET)
for path in files: path.unlink()
print('BGE-M3 ready; SHA256 verified', flush=True)
