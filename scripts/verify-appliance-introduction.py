from pathlib import Path
import json,subprocess,hashlib,wave
import numpy as np
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'deliverables/Work一体机客户演示-20261126';WORK=ROOT/'.runtime/appliance/video-20261126';video=OUT/'Work一体机-客户演示介绍.mp4'
def run(cmd):return subprocess.check_output(cmd,cwd=ROOT,stderr=subprocess.PIPE)
meta=json.loads(run(['ffprobe','-v','error','-show_format','-show_streams','-show_chapters','-of','json',str(video)]));v=next(s for s in meta['streams'] if s['codec_type']=='video');a=next(s for s in meta['streams'] if s['codec_type']=='audio');assert (v['width'],v['height'],v['codec_name'],a['codec_name'])==(1920,1080,'h264','aac');assert abs(float(v['duration'])-float(a['duration']))<0.3
run(['ffmpeg','-v','error','-i',str(video),'-f','null','-']);chapters=json.loads((OUT/'章节索引.json').read_text('utf8'));assert len(chapters)==14;rec=json.loads((WORK/'recording.json').read_text('utf8'));assert not rec['errors'];assert len(rec['shots'])==11
wav=WORK/'verify-audio.wav';run(['ffmpeg','-v','error','-y','-i',str(video),'-vn','-ac','1','-ar','16000',str(wav)])
with wave.open(str(wav)) as w:data=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16);rate=w.getframerate()
checks=[];frames=[]
for c in chapters:
 start,end=c['start'],c['end'];sample=data[int((start+1)*rate):int((end-1)*rate)];rms=float(np.sqrt(np.mean(sample.astype(float)**2)));assert rms>100,(c['id'],rms)
 point=start+min(end-start-1,max(3,(end-start)*0.6));path=WORK/(c['id']+'-verified.png');run(['ffmpeg','-v','error','-y','-ss',str(point),'-i',str(video),'-frames:v','1',str(path)]);frames.append((c['title'],path));checks.append({'chapter':c['id'],'rms':round(rms,1),'time':round(point,2)})
sheet=Image.new('RGB',(1440,math_rows:=((len(frames)+2)//3)*300),'#e4ebef');d=ImageDraw.Draw(sheet);font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',18)
for i,(name,path) in enumerate(frames):
 x=(i%3)*480;y=(i//3)*300;im=Image.open(path);im.thumbnail((480,270));sheet.paste(im,(x,y));d.text((x+10,y+276),name,font=font,fill='#203846')
sheet.save(OUT/'视频画面核对.png');result={'durationSeconds':float(meta['format']['duration']),'resolution':'1920x1080','codec':'H264/AAC','chapters':14,'actualScreenChapters':11,'decode':'passed','audioChecks':checks,'sha256':hashlib.sha256(video.read_bytes()).hexdigest(),'bytes':video.stat().st_size,'actualFlow':json.loads((WORK/'demo.json').read_text('utf8'))['runId'],'notice':'实际系统录屏；虚构演示数据；中文合成配音；后台等待与操作时间经过剪辑；25人容量需按客户最终硬件与业务负载验收'}
(OUT/'视频验证.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),'utf8');print(json.dumps({k:v for k,v in result.items() if k!='audioChecks'},ensure_ascii=False))
