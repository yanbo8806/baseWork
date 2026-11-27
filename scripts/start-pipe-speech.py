"""Download optional local Chinese ASR model and start the private speech container for one installation."""
import argparse,hashlib,json,urllib.request,zipfile,shutil,importlib.util,concurrent.futures
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def main():
 p=argparse.ArgumentParser();p.add_argument('--instance',required=True);p.add_argument('--prepare-only',action='store_true');args=p.parse_args()
 spec=importlib.util.spec_from_file_location('pipe_manage',ROOT/'scripts/manage-standalone.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
 folder,state=m.load_install(args.instance)
 if 'pipe' not in state['modules']:raise ValueError('Pipe module required')
 destination=folder/'speech-model';cache=folder/'speech-download';cache.mkdir(exist_ok=True)
 if not (destination/'am/final.mdl').is_file():
  archive=cache/'vosk-model-small-cn-0.22.zip'
  if not archive.exists() or not zipfile.is_zipfile(archive):
   print('Downloading the optional public Chinese model in verified byte ranges...',flush=True)
   url='https://alphacephei.com/vosk/models/vosk-model-small-cn-0.22.zip';size=43898754;chunk=1024*1024
   def part(index):
    start=index*chunk;end=min(size-1,start+chunk-1);path=cache/('model.part'+str(index));expected=end-start+1
    if path.exists() and path.stat().st_size==expected:return path
    for attempt in range(3):
     try:
      request=urllib.request.Request(url,headers={'Range':'bytes='+str(start)+'-'+str(end)})
      with urllib.request.urlopen(request,timeout=100) as response:
       if response.status!=206:raise ValueError('Server does not support bounded range download')
       data=response.read(expected+1)
      if len(data)!=expected:raise ValueError('Incomplete model range')
      path.write_bytes(data);return path
     except Exception:
      if attempt==2:raise
   with concurrent.futures.ThreadPoolExecutor(max_workers=12) as workers:parts=list(workers.map(part,range((size+chunk-1)//chunk)))
   temporary=cache/'model.complete.zip'
   with temporary.open('wb') as output:
    for path in parts:
     with path.open('rb') as source:shutil.copyfileobj(source,output)
   if not zipfile.is_zipfile(temporary):raise ValueError('Downloaded model archive is invalid')
   temporary.replace(archive)
  with zipfile.ZipFile(archive) as z:
   if sum(i.file_size for i in z.infolist())>300*1024*1024:raise ValueError('Unexpected model size')
   for member in z.infolist():
    parts=Path(member.filename).parts
    if not parts or parts[0]!='vosk-model-small-cn-0.22' or '..' in parts:raise ValueError('Unexpected model path')
    target=(destination/Path(*parts[1:])).resolve()
    if not target.is_relative_to(destination.resolve()):raise ValueError('Unsafe model path')
    if member.is_dir():target.mkdir(parents=True,exist_ok=True)
    else:
     target.parent.mkdir(parents=True,exist_ok=True)
     with z.open(member) as source,target.open('wb') as output:shutil.copyfileobj(source,output)
  (cache/'source.json').write_text(json.dumps({'url':'https://alphacephei.com/vosk/models/vosk-model-small-cn-0.22.zip','sha256':hashlib.sha256(archive.read_bytes()).hexdigest(),'license':'Apache-2.0'},indent=2),'utf8')
 if args.prepare_only:print('Optional speech model prepared.',flush=True);return
 release=Path(state['release']);cmd=m.command(folder,state,release)
 m.run(cmd+['--profile','speech','up','-d','--build','speech']);m.wait_for(cmd,['speech'],120)
 print('Local speech recognition is ready; no host port exposed.',flush=True)
if __name__=='__main__':main()
