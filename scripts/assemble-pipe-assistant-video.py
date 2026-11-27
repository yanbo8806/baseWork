"""Encode actual assistant interactions with Mandarin narration and open subtitles."""
from pathlib import Path
import json,subprocess,wave,hashlib,html
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[1];WORK=ROOT/'.runtime/pipe-erp/assistant/demo';OUT=ROOT/'deliverables/pipe-erp-assistant-20261121';OUT.mkdir(exist_ok=True);ENC=WORK/'encoded';ENC.mkdir(exist_ok=True)
story=json.loads((ROOT/'scripts/pipe-assistant-demo-story.json').read_text('utf8'));recording=json.loads((WORK/'recording.json').read_text('utf8'));shots=recording['shots'];timeline=[];subtitles=[];elapsed=0;ordered=[]
def run(cmd):
 r=subprocess.run(cmd,cwd=ROOT,capture_output=True)
 if r.returncode:raise RuntimeError(r.stderr.decode('utf8','replace')[-2000:])
 return r.stdout
def timecode(seconds):return f'{int(seconds//3600):02}:{int(seconds%3600//60):02}:{int(seconds%60):02},{int(seconds%1*1000):03}'
def asscode(seconds):return f'{int(seconds//3600)}:{int(seconds%3600//60):02}:{seconds%60:05.2f}'
def pieces(text):
 import re
 out=[]
 for part in re.findall(r'[^。；！？]+[。；！？]?',text):
  while len(part)>32:
   cut=part.rfind('，',0,33)+1
   if cut<10:cut=32
   out.append(part[:cut]);part=part[cut:]
  if part:out.append(part)
 return out
for chapter in story['chapters']:
 start=elapsed
 for item in chapter['shots']:
  key=item['id'];record=shots[key];audio=WORK/'audio'/(key+'.wav')
  with wave.open(str(audio),'rb') as w:audio_duration=w.getnframes()/w.getframerate()
  length=max(record['duration']+1,audio_duration+1.2);parts=pieces(item['text']);total=sum(len(p) for p in parts);cursor=.35;entries=[]
  for p in parts:
   end=cursor+audio_duration*len(p)/total;entries.append((cursor,end,p));subtitles.append((elapsed+cursor,elapsed+end,p));cursor=end
  ass=ENC/(key+'.ass');ass.write_text('[Script Info]\nScriptType: v4.00+\nPlayResX: 1920\nPlayResY: 1080\n[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\nStyle: Default,Microsoft YaHei,34,&H00FFFFFF,&H00FFFFFF,&H00101E28,&H00000000,0,0,0,0,100,100,0,0,1,1,0,2,100,100,32,1\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n'+''.join(f'Dialogue: 0,{asscode(s)},{asscode(e)},Default,,0,0,0,,{t}\n' for s,e,t in entries),'utf8')
  overlay=ENC/(key+'.png');im=Image.new('RGBA',(1920,1080),(0,0,0,0));d=ImageDraw.Draw(im);d.rectangle((0,0,1920,62),fill='#10392f');d.rectangle((0,976,1920,1080),fill=(9,30,27,240));d.text((50,14),chapter['title'],font=ImageFont.truetype('C:/Windows/Fonts/msyhbd.ttc',28),fill='white');d.text((1430,20),'实际系统录屏 · 演示数据',font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',20),fill='#b9d9cd')
  if record['mobile']:
   d.text((180,260),'员工手机端',font=ImageFont.truetype('C:/Windows/Fonts/msyhbd.ttc',49),fill='#9edbc0');d.text((180,365),'本人数据 · 按岗授权',font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',31),fill='white')
  im.save(overlay);video=Path(record['video']);target=ENC/(key+'.mp4');scale='scale=416:900,pad=1920:1080:1180:70:color=0x102f28' if record['mobile'] else 'scale=1600:900,pad=1920:1080:160:70:color=0x102f28'
  graph=f'[0:v]setpts=PTS-STARTPTS,{scale},fps=25,tpad=stop_mode=clone:stop_duration={length}[v];[v][2:v]overlay,ass={ass.relative_to(ROOT).as_posix()}[out];[1:a]adelay=350,apad,afade=t=out:st={length-.4}:d=0.3[a]'
  run(['ffmpeg','-hide_banner','-loglevel','error','-y','-ss',str(max(0,record['offset'])),'-t',str(record['duration']+.3),'-i',str(video),'-i',str(audio),'-loop','1','-i',str(overlay),'-filter_complex',graph,'-map','[out]','-map','[a]','-t',str(length),'-c:v','libx264','-preset','veryfast','-crf','21','-pix_fmt','yuv420p','-c:a','aac','-b:a','128k','-ar','48000','-ac','2',str(target)])
  ordered.append(target);elapsed+=length;print('ENCODED '+key,flush=True)
 timeline.append({'id':chapter['id'],'title':chapter['title'],'start':start,'end':elapsed})
concat=ENC/'concat.txt';concat.write_text(''.join("file '"+p.resolve().as_posix()+"'\n" for p in ordered),'utf8');metadata=ENC/'chapters.txt';metadata.write_text(';FFMETADATA1\ntitle='+story['title']+'\ncomment=真实系统录屏，合成业务数据与中文合成配音；企业微信待客户实机联调\n'+''.join(f'[CHAPTER]\nTIMEBASE=1/1000\nSTART={round(c["start"]*1000)}\nEND={round(c["end"]*1000)}\ntitle={c["title"]}\n' for c in timeline),'utf8');video=OUT/'业务助手与企业微信适配.mp4';run(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','concat','-safe','0','-i',str(concat),'-i',str(metadata),'-map_metadata','1','-map_chapters','1','-c','copy','-movflags','+faststart',str(video)])
(OUT/'中文字幕.srt').write_text(''.join(f'{i}\n{timecode(s)} --> {timecode(e)}\n{t}\n\n' for i,(s,e,t) in enumerate(subtitles,1)),'utf8');(OUT/'chapters.json').write_text(json.dumps(timeline,ensure_ascii=False,indent=2),'utf8');(OUT/'演示讲稿.md').write_text('# '+story['title']+'\n\n实际系统录屏，合成演示数据与中文合成配音。当前运行模型为Qwen3-4B-Instruct量化版，指定1.7B微调权重等待准确来源。企业微信未使用客户凭据，仍需手机实测。\n\n'+'\n\n'.join('## '+c['title']+'\n\n'+'\n\n'.join(s['text'] for s in c['shots']) for c in story['chapters']),'utf8')
buttons=''.join('<button data-time="'+str(c['start'])+'">'+html.escape(c['title'])+'</button>' for c in timeline);(OUT/'播放演示.html').write_text('<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'+story['title']+'</title><style>body{margin:0;background:#edf3f0;color:#213d34;font:16px "Microsoft YaHei",sans-serif}main{max-width:1300px;margin:25px auto;padding:0 20px}h1{font-size:25px}video{width:100%;background:#123b30;border-radius:10px}nav{display:flex;flex-wrap:wrap;gap:10px;margin:18px 0}button{padding:12px 18px;background:white;color:#215a43;border:1px solid #c3d7ca;border-radius:7px;cursor:pointer}p{line-height:1.8;color:#596e63}</style><main><h1>'+story['title']+'</h1><video id="demo" controls preload="metadata" src="业务助手与企业微信适配.mp4"></video><nav>'+buttons+'</nav><p>真实系统录屏，演示数据与中文合成配音。企业微信需要客户凭据和手机联调；当前本地模型为 Qwen3-4B-Instruct 量化版。</p></main><script>document.querySelectorAll("button").forEach(b=>b.onclick=()=>{let v=document.querySelector("video");v.currentTime=Number(b.dataset.time);v.play()})</script></html>','utf8');print('READY '+str(round(elapsed,2))+' seconds',flush=True)
