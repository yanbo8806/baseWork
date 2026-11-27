"""Verify a pipe customer demo video package, including the correction package."""
import argparse,hashlib,json,math,subprocess,wave
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[1]
def command(args):
 r=subprocess.run(args,capture_output=True)
 if r.returncode: raise RuntimeError(r.stderr.decode('utf8',errors='replace')[-2000:])
 return r
def main():
 p=argparse.ArgumentParser();p.add_argument('--round-two',action='store_true');p.add_argument('--customer-corrections',action='store_true');p.add_argument('--full-requirements',action='store_true');args=p.parse_args();args.full_requirements=args.full_requirements or args.round_two
 out=ROOT/('deliverables/pipe-erp-round2-20261121' if args.round_two else 'deliverables/pipe-erp-full-requirements-20261121' if args.full_requirements else 'deliverables/pipe-erp-customer-corrections-20261121' if args.customer_corrections else 'deliverables/pipe-erp-demo-20261120')
 work=ROOT/('.runtime/pipe-erp/video/round-two' if args.round_two else '.runtime/pipe-erp/video/full-requirements' if args.full_requirements else '.runtime/pipe-erp/video/customer-corrections' if args.customer_corrections else '.runtime/pipe-erp/video')
 video=out/('管材ERP-需求逐项实操演示.mp4' if args.full_requirements else '管材ERP-客户需求修正补充.mp4' if args.customer_corrections else '管材ERP-客户需求全流程演示.mp4')
 story=json.loads((ROOT/'scripts'/('pipe-round2-story.json' if args.round_two else 'pipe-full-demo-story.json' if args.full_requirements else 'pipe-customer-demo-story.json' if args.customer_corrections else 'pipe-video-story.json')).read_text('utf8'))
 meta=json.loads(command(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(video)]).stdout)
 streams=meta['streams'];v=next(x for x in streams if x['codec_type']=='video');a=next(x for x in streams if x['codec_type']=='audio')
 assert v['width']==1920 and v['height']==1080 and v['codec_name']=='h264' and a['codec_name']=='aac'
 assert abs(float(v['duration'])-float(a['duration']))<.2
 command(['ffmpeg','-v','error','-i',str(video),'-f','null','-'])
 record=json.loads((work/('edit-decisions.json' if args.round_two else 'recording.json')).read_text('utf8'));shots={s['key']:s for s in record['shots'] if s.get('ok')}
 order=[c['id']+'-'+str(i+1) for c in story['chapters'] for i in range(len(c['shots']))];assert set(order)==set(shots)
 if args.round_two:assert all(s.get('version')==record['version'] for s in shots.values()),'All new recordings must use the same release'
 extracted=work/'final-corrections-audio.wav';command(['ffmpeg','-v','error','-y','-i',str(video),'-vn','-ac','1','-ar','16000',str(extracted)])
 with wave.open(str(extracted)) as wav:
  import numpy as np
  data=np.frombuffer(wav.readframes(wav.getnframes()),dtype=np.int16);rate=wav.getframerate();assert np.max(np.abs(data.astype(np.int32)))>500
  elapsed=0;audio_checks=[]
  for key in order:
   shot=shots[key];part=data[int((elapsed+.4)*rate):int((elapsed+shot['audioDuration'])*rate)];rms=float(np.sqrt(np.mean(part.astype(float)**2)));assert rms>100,(key,rms);audio_checks.append({'key':key,'audioRms':round(rms,1)});elapsed+=shot['duration']
 result={'version':record['version'],'durationSeconds':float(meta['format']['duration']),'bytes':video.stat().st_size,'resolution':'1920x1080','videoCodec':'H.264','audioCodec':'AAC','chapters':len(story['chapters']),'recordedShots':len(shots),'fullDecode':'passed','audioChecks':audio_checks,'sha256':hashlib.sha256(video.read_bytes()).hexdigest(),'notice':'Chinese synthesized narration; actual UI with synthetic QA data; external connectors require customer configuration'}
 (out/'视频验证.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),'utf8');print(json.dumps({k:v for k,v in result.items() if k!='audioChecks'},ensure_ascii=False))
if __name__=='__main__':main()
