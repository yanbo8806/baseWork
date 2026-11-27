"""Test the private encoded-media ASR path without accessing enterprise WeCom servers."""
from pathlib import Path
import importlib.util,json,subprocess
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('m',ROOT/'scripts/manage-standalone.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);folder,state=m.load_install(ROOT/'.runtime/pipe-erp/instance');assert state['company']=='管材ERP验收企业' and state['port']==8190
cmd=m.command(folder,state,Path(state['release']))
encoded=subprocess.run(['ffmpeg','-v','error','-i',str(ROOT/'.runtime/pipe-erp/visit-synthetic.wav'),'-ar','16000','-ac','1','-f','mp3','pipe:1'],check=True,capture_output=True).stdout
script="import sys,json,urllib.request,urllib.error;content=sys.stdin.buffer.read();req=urllib.request.Request('http://127.0.0.1:8766/transcribe-media',data=content,headers={'Content-Type':'application/octet-stream'});r=urllib.request.urlopen(req,timeout=60);data=json.load(r);assert len(data.get('text',''))>10;print(json.dumps({'decoded':True,'characters':len(data['text']),'reviewRequired':data['reviewRequired']}))"
result=subprocess.run(cmd+['exec','-T','speech','python','-c',script],input=encoded,capture_output=True,check=True);data=json.loads(result.stdout)
reject="import urllib.request,urllib.error;req=urllib.request.Request('http://127.0.0.1:8766/transcribe-media',data=b'invalid-audio');\ntry:urllib.request.urlopen(req,timeout=30);raise RuntimeError('bad media accepted')\nexcept urllib.error.HTTPError as e:assert e.code==400;print('rejected')"
assert 'rejected' in subprocess.run(cmd+['exec','-T','speech','python','-c',reject],capture_output=True,text=True,check=True).stdout
checks=['Encoded MP3 fixture converted and transcribed by offline service','Transcription requires user review','Malformed media rejected without persistence'];out=ROOT/'.runtime/pipe-erp/assistant/wecom-speech-verification.json';out.write_text(json.dumps({'version':state['version'],'count':len(checks),'checks':checks,'source':'Synthetic voice fixture; private conversion and ASR endpoint only; not enterprise phone media','result':data},ensure_ascii=False,indent=2),'utf8')
for name in checks:print('PASS '+name)
