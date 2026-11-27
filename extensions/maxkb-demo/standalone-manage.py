"""Self-contained demo installer. Requires Docker Compose and Python 3.11+."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import secrets
import subprocess

ROOT=Path(__file__).resolve().parent
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('action',choices=['start','stop','status','validate'])
parser.add_argument('--instance',type=Path,default=ROOT/'instance')
parser.add_argument('--model-file',type=Path,default=ROOT/'models/qwen3-4b-instruct-q4km.gguf')
parser.add_argument('--port',type=int,default=8188)
args=parser.parse_args()
if not 1024<=args.port<=65535:raise SystemExit('Port must be 1024..65535')
instance=args.instance.resolve();model=args.model_file.resolve()
instance.mkdir(parents=True,exist_ok=True)
state=instance/'private-config.json'
if state.exists():
    private=json.loads(state.read_text(encoding='utf-8'))
else:
    private={'username':'admin','adminPassword':secrets.token_urlsafe(24),'bridgeSecret':secrets.token_urlsafe(40),
        'taskSecret':secrets.token_urlsafe(40),'dbPassword':secrets.token_urlsafe(24),'redisPassword':secrets.token_urlsafe(24),
        'baseUrl':'http://model:8080/v1','model':'work-maxkb-local','apiKey':'work-local'}
    state.write_text(json.dumps(private,indent=2),encoding='utf-8')
project='work-ai-'+hashlib.sha256(str(instance).encode()).hexdigest()[:10]
compose=instance/'compose.json'
env={'WORK_EDITION':'standalone','MAXKB_CONFIG_TYPE':'ENV','LANGCHAIN_OPENAI_STREAM_CHUNK_TIMEOUT_S':'300','TZ':'Asia/Shanghai','WORK_BRIDGE_SECRET':private['bridgeSecret'],
    'MAXKB_SECRET_KEY':private['taskSecret'],'MAXKB_HMAC_SIGNED_SERIALIZER_SECRET_KEY':private['taskSecret'],
    'POSTGRES_PASSWORD':private['dbPassword'],'MAXKB_DB_PASSWORD':private['dbPassword'],
    'REDIS_PASSWORD':private['redisPassword'],'MAXKB_REDIS_PASSWORD':private['redisPassword']}
config={'name':project,'services':{
 'model':{'image':'ghcr.io/ggml-org/llama.cpp:server@sha256:b32890309c1a33a534a01b0b461e953dc2c5a6bac20213abcf48e22847a19c85',
    'command':['--model','/models/model.gguf','--alias','work-maxkb-local','--host','0.0.0.0','--port','8080','--ctx-size','16384','--parallel','1','--threads','8','--n-gpu-layers','0','--no-warmup','--log-disable'],
    'volumes':[{'type':'bind','source':str(model),'target':'/models/model.gguf','read_only':True}],
    'restart':'unless-stopped','mem_limit':'7g','healthcheck':{'test':['CMD','curl','-fsS','http://127.0.0.1:8080/health'],'interval':'10s','timeout':'5s','retries':24}},
 'studio':{'image':'work-maxkb-demo:2026.11.23.1','build':{'context':str(ROOT/'source')},'environment':env,
    'volumes':['data:/opt/maxkb'],'ports':[f'127.0.0.1:{args.port}:8080'],'restart':'unless-stopped','mem_limit':'6g','shm_size':'256m',
    'depends_on':{'model':{'condition':'service_healthy'}},
    'healthcheck':{'test':['CMD','python','-c',"import urllib.request;urllib.request.urlopen('http://127.0.0.1:8080/work-demo/config',timeout=5)"],'interval':'15s','timeout':'8s','retries':30,'start_period':'120s'}}},'volumes':{'data':{}}}
config['services']['examples']={'image':'work-maxkb-demo:2026.11.23.1','entrypoint':['python','/opt/work-demo/example_server.py'],'restart':'unless-stopped','mem_limit':'128m','read_only':True,'cap_drop':['ALL'],'security_opt':['no-new-privileges:true'],'healthcheck':{'test':['CMD','python','-c',"import urllib.request;urllib.request.urlopen('http://localhost:8080/health')"],'interval':'15s','timeout':'4s','retries':5}}
if args.action in ('start','validate'):
    if not model.is_file():raise SystemExit('Specify an existing Qwen3 4B Instruct GGUF using --model-file.')
    compose.write_text(json.dumps(config,ensure_ascii=False,indent=2),encoding='utf-8')
if not compose.exists():raise SystemExit('Instance is not installed.')
command=['docker','compose','-p',project,'-f',str(compose)]
if args.action=='validate':
    subprocess.run(command+['config','--quiet'],check=True)
    print('Configuration valid. Independent of Work platform; no credentials printed.')
elif args.action=='start':
    subprocess.run(command+['up','-d','--build','--wait','--wait-timeout','300'],check=True)
    result=subprocess.run(command+['exec','-T','studio','python','/opt/work-demo/seed.py'],input=json.dumps(private).encode(),capture_output=True)
    (instance/'seed.log').write_bytes(result.stdout+result.stderr)
    if result.returncode:raise SystemExit('Template setup failed; see instance/seed.log. Existing data is preserved.')
    gallery=subprocess.run(command+['exec','-T','studio','python','/opt/work-demo/seed_gallery.py'],capture_output=True)
    (instance/'gallery.log').write_bytes(gallery.stdout+gallery.stderr)
    if gallery.returncode:raise SystemExit('Gallery setup failed; see instance/gallery.log. Existing data is preserved.')
    print(f'Ready: http://localhost:{args.port}/work-demo/; credentials: {state}')
else:
    subprocess.run(command+(['stop'] if args.action=='stop' else ['ps']),check=True)
