"""Enable private OCR workers for one installer-owned pipe instance. No public ports."""
from pathlib import Path
import argparse,importlib.util,json,secrets,subprocess,shutil
ROOT=Path(__file__).resolve().parents[1]
def main():
 p=argparse.ArgumentParser();p.add_argument('--instance',required=True);args=p.parse_args()
 spec=importlib.util.spec_from_file_location('manage',ROOT/'scripts/manage-standalone.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
 folder,state=m.load_install(args.instance);assert 'pipe' in state['modules']
 release=Path(state['release']);shared_models=ROOT/'.runtime/ocr/models';models=folder/'ocr-models';cache=ROOT/'.runtime/ocr/cache'
 if not models.exists():shutil.copytree(shared_models,models)
 assert (models/'manifests/registry.ollama.ai/longwayxu/xiaomi-ocr-0/bf16').is_file(),'Download the pinned OCR model first'
 assert (cache/'PP-DocLayoutV3/inference.pdiparams').is_file(),'Download the pinned layout model first'
 private=json.loads((folder/'private-env.json').read_text('utf8'));private.setdefault('WORK_OCR_TOKEN',secrets.token_urlsafe(32));m.save(folder/'private-env.json',private)
 override={'services':{'api':{'environment':{'WORK_OCR_TOKEN':'${WORK_OCR_TOKEN}','WORK_OCR_URL':'http://ocr-inference:8012'}},
 'ocr-inference':{'image':'ollama/ollama@sha256:b2f0122c476bc9fe7ce679d8bb4bd555351e25e2554eefb156f61cb0a89cf429','restart':'unless-stopped','environment':{'OLLAMA_HOST':'127.0.0.1:11434','OLLAMA_MODELS':'/models','OLLAMA_NUM_PARALLEL':'1','OLLAMA_CONTEXT_LENGTH':'8192','CUDA_VISIBLE_DEVICES':'-1'},'volumes':[models.as_posix()+':/models'],'mem_limit':'8g','cpus':8,'healthcheck':{'test':['CMD','/bin/ollama','list'],'interval':'15s','timeout':'5s','retries':12}},
 'ocr-worker':{'image':'work-xiaomi-ocr:0.1.0','restart':'unless-stopped','network_mode':'service:ocr-inference','depends_on':{'ocr-inference':{'condition':'service_healthy'}},'environment':{'WORK_OCR_TOKEN':'${WORK_OCR_TOKEN}','XIAOMI_OCR_BACKEND':'ollama','XIAOMI_OCR_LOCAL_URL':'http://127.0.0.1:11434/v1','XIAOMI_OCR_MODEL':'longwayxu/xiaomi-ocr-0:bf16','XIAOMI_OCR_REPO':'/opt/xiaomi-ocr','XIAOMI_OCR_MAX_TOKENS':'3072','XIAOMI_OCR_LAYOUT_DEVICE':'cpu','XIAOMI_OCR_LAYOUT_MODEL_DIR':'/cache/PP-DocLayoutV3','PADDLE_PDX_DISABLE_MODEL_SOURCE_CHECK':'True','OMP_NUM_THREADS':'4','MKL_NUM_THREADS':'4'},'volumes':[(folder/'ocr-state').as_posix()+':/state',cache.as_posix()+':/cache:ro'],'mem_limit':'6g','cpus':4,'cap_drop':['ALL'],'security_opt':['no-new-privileges:true'],'healthcheck':{'test':['CMD','/opt/ocr-venv/bin/python','-c',"import urllib.request;urllib.request.urlopen('http://127.0.0.1:8012/health',timeout=3)"],'interval':'15s','timeout':'5s','retries':12}}}}
 (folder/'ocr-state').mkdir(exist_ok=True);m.save(folder/'ocr-compose.json',override)
 cmd=m.command(folder,state,release)
 subprocess.run(cmd+['up','-d','ocr-inference','ocr-worker'],check=True);m.wait_for(cmd,['ocr-inference','ocr-worker'])
 subprocess.run(cmd+['up','-d','--no-deps','--force-recreate','api'],check=True);m.wait_for(cmd,['api'])
 print('Private OCR enabled for this instance. First real image recognition remains the readiness test.')
if __name__=='__main__':main()
