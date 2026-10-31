"""Download licensed demo footage once with checksum verification; preserve edited Frigate config."""
from work_api import ROOT
import hashlib,os,shutil,subprocess
target=ROOT/'.runtime/media/sintel-trailer.mp4'
digest='b670602fa00934ca27c4351bb0efe7ea7a07fae57284e44226025eeed7c51254'
target.parent.mkdir(parents=True,exist_ok=True)
if not target.exists() or hashlib.sha256(target.read_bytes()).hexdigest()!=digest:
    temp=target.with_suffix('.download')
    subprocess.run(['curl.exe' if os.name=='nt' else 'curl','--proxy',os.environ.get('MODEL_FETCH_PROXY','http://127.0.0.1:61500'),'-fLsS','--retry','3','--max-time','120','https://media.w3.org/2010/05/sintel/trailer.mp4','-o',str(temp)],check=True)
    if hashlib.sha256(temp.read_bytes()).hexdigest()!=digest:raise RuntimeError('Sintel checksum mismatch')
    temp.replace(target)
config=ROOT/'.runtime/frigate/config.yml'
config.parent.mkdir(parents=True,exist_ok=True)
if not config.exists():shutil.copyfile(ROOT/'deploy/video/config.yml',config)
print('Verified Sintel demo footage; existing camera configuration retained')
