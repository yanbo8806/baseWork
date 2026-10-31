"""Fetch pinned MIT viewer modules and explicitly CC0 Kenney city models from GitHub."""
from work_api import ROOT
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import hashlib,json,subprocess

park_commit='46d2ff03fa0118fc7d61173b913a2e4f580b5083'
kenney_commit='4535092b740b378b700efd9df9e27a631815b84a'
destination=ROOT/'extensions/park'
manifest_path=destination/'sources.json'
if manifest_path.exists():
    manifest=json.loads(manifest_path.read_text('utf8'))
    for item in manifest:
        path=destination/item['path']
        if not path.exists():
            if item.get('modified'):raise RuntimeError('Restore the modified viewer module from Git: '+item['path'])
            path.parent.mkdir(parents=True,exist_ok=True)
            subprocess.run(['curl.exe','--proxy','http://127.0.0.1:61500','-fsSL','--retry','3','--max-time','90',item['source'],'-o',str(path)],check=True)
        if hashlib.sha256(path.read_bytes()).hexdigest()!=item['sha256']:raise RuntimeError('Asset checksum changed: '+item['path'])
    print('Verified',len(manifest),'versioned scene files')
    raise SystemExit()
tree=json.loads((ROOT/'.runtime/research/smartpark-tree.json').read_text('utf8'))['tree']
files=[]
for entry in tree:
    path=entry['path']
    if entry['type']=='blob' and any(path.startswith('src/components/three/modules/'+name+'/') for name in ['Viewer','MouseEvent','Lights','SkyBoxs']):
        target=destination/'vendor/smartpark'/path.split('modules/',1)[1]
        files.append((f'https://raw.githubusercontent.com/zenitlab/smartPark-3D/{park_commit}/{path}',target))
kenney=json.loads((ROOT/'.runtime/research/kenney-city-tree.json').read_text('utf8'))['tree']
for entry in kenney:
    path=entry['path']
    if path.startswith('models/') and path.endswith(('.glb','.png')):
        files.append((f'https://raw.githubusercontent.com/kenneyNL/Starter-Kit-City-Builder/{kenney_commit}/{path}',destination/'public'/path))
files += [(f'https://raw.githubusercontent.com/zenitlab/smartPark-3D/{park_commit}/LICENSE',destination/'vendor/smartpark/LICENSE'),
          (f'https://raw.githubusercontent.com/kenneyNL/Starter-Kit-City-Builder/{kenney_commit}/LICENSE.md',destination/'public/models/LICENSE.md'),
          (f'https://raw.githubusercontent.com/kenneyNL/Starter-Kit-City-Builder/{kenney_commit}/README.md',destination/'public/models/SOURCE.md')]
def fetch(item):
    url,path=item;path.parent.mkdir(parents=True,exist_ok=True)
    if not path.exists():subprocess.run(['curl.exe','--proxy','http://127.0.0.1:61500','-fsSL','--retry','3','--max-time','90',url,'-o',str(path)],check=True)
    return {'source':url,'path':path.relative_to(destination).as_posix(),'sha256':hashlib.sha256(path.read_bytes()).hexdigest()}
with ThreadPoolExecutor(max_workers=6) as pool:manifest=list(pool.map(fetch,files))
(destination/'sources.json').write_text(json.dumps(manifest,indent=2),'utf8')
print('Fetched',len(manifest),'pinned source and asset files')
