"""Decode all streams, inspect every chapter and verify non-silent narration."""
from pathlib import Path
import hashlib,json,subprocess,wave
import numpy as np
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'deliverables/pipe-erp-assistant-20261121';WORK=ROOT/'.runtime/pipe-erp/assistant/demo';video=OUT/'业务助手与企业微信适配.mp4'
def run(cmd):
 result=subprocess.run(cmd,capture_output=True,check=True);return result.stdout
meta=json.loads(run(['ffprobe','-v','error','-show_streams','-show_format','-show_chapters','-of','json',str(video)]));v=next(s for s in meta['streams'] if s['codec_type']=='video');a=next(s for s in meta['streams'] if s['codec_type']=='audio')
assert v['width']==1920 and v['height']==1080 and v['codec_name']=='h264' and a['codec_name']=='aac';assert abs(float(v['duration'])-float(a['duration']))<.2
run(['ffmpeg','-v','error','-i',str(video),'-f','null','-'])
audio=WORK/'verify-audio.wav';run(['ffmpeg','-v','error','-y','-i',str(video),'-vn','-ac','1','-ar','16000',str(audio)])
with wave.open(str(audio)) as w:data=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16);rate=w.getframerate()
story=json.loads((ROOT/'scripts/pipe-assistant-demo-story.json').read_text('utf8'));records=json.loads((WORK/'recording.json').read_text('utf8'));checks=[];elapsed=0;frames=[]
for chapter in story['chapters']:
 for shot in chapter['shots']:
  key=shot['id'];encoded=WORK/'encoded'/(key+'.mp4');m=json.loads(run(['ffprobe','-v','error','-show_format','-of','json',str(encoded)]));duration=float(m['format']['duration'])
  with wave.open(str(WORK/'audio'/(key+'.wav'))) as w:voice=w.getnframes()/w.getframerate()
  part=data[int((elapsed+.4)*rate):int((elapsed+voice)*rate)];rms=float(np.sqrt(np.mean(part.astype(float)**2)));assert rms>100,(key,rms)
  frame=WORK/(key+'-verified.png');point=elapsed+min(duration-1,max(2,records['shots'][key]['duration']-.5));run(['ffmpeg','-v','error','-y','-ss',str(point),'-i',str(video),'-frames:v','1',str(frame)]);frames.append((key,frame));checks.append({'shot':key,'audioRms':round(rms,1),'verifiedFrameAt':round(point,2)});elapsed+=duration
assert len(meta['chapters'])==6 and len(checks)==11
sheet=Image.new('RGB',(1440,1365),'#e9f0ec');d=ImageDraw.Draw(sheet);font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',17)
for i,(key,frame) in enumerate(frames):
 x=(i%3)*480;y=(i//3)*340;im=Image.open(frame);im.thumbnail((480,270));sheet.paste(im,(x,y));d.text((x+10,y+280),key,fill='#28483a',font=font)
sheet.save(OUT/'视频画面核对.png')
result={'version':records['version'],'durationSeconds':float(meta['format']['duration']),'resolution':'1920x1080','codec':'H264/AAC','chapters':6,'recordedShots':11,'decode':'passed','audioChecks':checks,'sha256':hashlib.sha256(video.read_bytes()).hexdigest(),'notice':'Actual application recording with synthetic business data and Mandarin synthesized narration; no client WeCom credentials used'}
(OUT/'视频验证.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),'utf8');print(json.dumps({k:v for k,v in result.items() if k!='audioChecks'},ensure_ascii=False))
