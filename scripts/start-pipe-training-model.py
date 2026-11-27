"""Enable the pinned local training model only on an installer-owned private Docker network."""
from pathlib import Path
import argparse,importlib.util,json,subprocess
ROOT=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser();parser.add_argument('--instance',required=True);parser.add_argument('--model',help='Verified local GGUF weight path');parser.add_argument('--manifest',help='JSON with sha256, name, source and license');args=parser.parse_args()
spec=importlib.util.spec_from_file_location('manage',ROOT/'scripts/manage-standalone.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
folder,state=m.load_install(args.instance);assert 'pipe' in state['modules']
if bool(args.model)!=bool(args.manifest):raise ValueError('Provide both --model and --manifest')
model=Path(args.model).resolve() if args.model else ROOT/'.runtime/models/qwen3-4b-instruct-q4km.gguf';manifest=json.loads((Path(args.manifest) if args.manifest else ROOT/'.runtime/models/model-manifest.json').read_text('utf8'))
assert model.is_file() and m.sha(model)==manifest['sha256'],'Pinned training model is missing or changed'
with model.open('rb') as stream:assert stream.read(4)==b'GGUF','Only GGUF weights are supported by this CPU runtime'
if args.model and not all(manifest.get(k) for k in ('name','source','license')):raise ValueError('Custom weights need a recorded name, source and license')
display_name=manifest.get('name') or 'Qwen3-4B-Instruct Q4_K_M'
if len(display_name)>200 or any(c in display_name for c in '\r\n'):raise ValueError('Invalid model display name')
override=folder/'ocr-compose.json';config=json.loads(override.read_text('utf8')) if override.exists() else {'services':{}}
config['services']['training-model']={'image':'ghcr.io/ggml-org/llama.cpp@sha256:b32890309c1a33a534a01b0b461e953dc2c5a6bac20213abcf48e22847a19c85','restart':'unless-stopped',
 'command':['--model','/model/training.gguf','--host','0.0.0.0','--port','8080','--alias','pipe-training-local','--ctx-size','8192','--threads','12','--n-gpu-layers','0','--parallel','1','--log-disable'],
 'volumes':[model.as_posix()+':/model/training.gguf:ro'],'mem_limit':'8g','cpus':12,'healthcheck':{'test':['CMD','curl','-f','http://127.0.0.1:8080/health'],'interval':'10s','timeout':'5s','retries':24,'start_period':'90s'}}
config['services'].setdefault('api',{}).setdefault('environment',{})['PIPE_LOCAL_MODEL_NAME']=display_name
config['services']['api']['environment']['PIPE_TRAINING_AI_URL']='http://training-model:8080/v1'
config['services']['api']['environment']['PIPE_TRAINING_AI_MODEL']='pipe-training-local'
m.save(folder/'local-language-model.json',{'name':display_name,'source':manifest.get('source',manifest.get('url','see model manifest')),'sha256':manifest['sha256'],'runtime':'llama.cpp CPU GGUF','model':str(model)})
m.save(override,config);cmd=m.command(folder,state,Path(state['release']))
subprocess.run(cmd+['up','-d','--no-deps','training-model'],check=True);m.wait_for(cmd,['training-model'])
print('Pinned local model ready on private network; no model port or credential exposed.')
