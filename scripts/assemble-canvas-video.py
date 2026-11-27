"""Create a customer-facing 1080p film from actual Work recordings, narration and Chinese captions."""
from pathlib import Path
import json,subprocess,wave,re,html,math,sys
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[1];WORK=ROOT/'.runtime/appliance/canvas-video';OUT=ROOT/'deliverables/Work统一工作台完整业务演示-20261126';OUT.mkdir(exist_ok=True);ENC=WORK/'encoded';ENC.mkdir(exist_ok=True)
story=json.loads((ROOT/'scripts/canvas-video-story.json').read_text('utf8'));rec=json.loads((WORK/'recording.json').read_text('utf8'));shots=rec['shots']
F='C:/Windows/Fonts/msyh.ttc';B='C:/Windows/Fonts/msyhbd.ttc';navy='#0c1c2a';teal='#28d4b4';white='#f0f6fa';muted='#9db4c4'
def font(size,bold=False):return ImageFont.truetype(B if bold else F,size)
def run(cmd):
 r=subprocess.run(cmd,cwd=ROOT,capture_output=True)
 if r.returncode:raise RuntimeError(r.stderr.decode('utf8','replace')[-3500:])
 return r.stdout
def wrap(text,size,max_width):
 f=font(size);lines=[];part=''
 for ch in text:
  if f.getlength(part+ch)>max_width and part:lines.append(part);part=''
  part+=ch
 if part:lines.append(part)
 return lines
def timecode(t):return f'{int(t//3600):02}:{int(t%3600//60):02}:{int(t%60):02},{int(t%1*1000):03}'
def asscode(t):return f'{int(t//3600)}:{int(t%3600//60):02}:{t%60:05.2f}'
def pieces(text):
 out=[]
 for part in re.findall(r'[^。；！？]+[。；！？]?',text):
  while len(part)>34:
   cut=max(part.rfind('，',0,35),part.rfind('、',0,35))+1
   if cut<12:cut=32
   out.append(part[:cut]);part=part[cut:]
  if part:out.append(part)
 return out
def logo(d,x,y,size=55):
 d.rounded_rectangle((x,y,x+size,y+size),radius=14,fill='#236bde');d.text((x+9,y+5),'W',font=font(size-17,True),fill='white')
def background():
 im=Image.new('RGB',(1920,1080),navy);d=ImageDraw.Draw(im)
 for y in range(1080):
  t=y/1080;d.line((0,y,1920,y),fill=(12+int(4*t),28+int(11*t),42+int(12*t)))
 for x in range(0,1920,80):d.line((x,0,x,1080),fill='#172d3c')
 for y in range(0,1080,80):d.line((0,y,1920,y),fill='#172d3c')
 return im
def card(c,index):
 im=background();d=ImageDraw.Draw(im);logo(d,95,65);d.text((172,76),'Work  企业开发与数据分析一体机',font=font(29,True),fill=white);d.text((95,182),'客户需求与实际系统演示  /  2026.11.26',font=font(19),fill=teal)
 if c['id']=='intro':
  d.text((95,267),'从业务开发',font=font(83,True),fill=white);d.text((95,374),'到有依据的决策',font=font(83,True),fill=white)
  d.text((100,514),story['subtitle'],font=font(29),fill=muted)
  for n,point in enumerate(c['points']):d.ellipse((102,620+n*73,114,632+n*73),fill=teal);d.text((139,605+n*73),point,font=font(29),fill=white)
  # A diagram drawn for this introduction, explicitly separate from the real product recordings.
  d.rounded_rectangle((1160,315,1710,780),radius=28,fill='#142e40',outline='#2a5267',width=2)
  d.text((1200,352),'本地一体机',font=font(40,True),fill=white)
  for row in range(3):
   y=433+row*88;d.rounded_rectangle((1203,y,1668,y+66),radius=10,fill='#1d4053');d.ellipse((1224,y+24,1240,y+40),fill=teal);d.line((1263,y+32,1605,y+32),fill='#4e7385',width=3);d.line((1625,y+22,1625,y+42),fill='#78a5b7',width=3)
  d.text((1202,716),'数据 / 应用 / 知识 / 报告',font=font(24),fill=muted)
 elif c['id']=='delivery':
  d.text((95,270),'按真实使用方式交付',font=font(73,True),fill=white);d.text((100,385),'本地离线为默认，联网检索可选',font=font(32),fill=muted)
  for n,point in enumerate(c['points']):
   y=482+n*90;d.rounded_rectangle((99,y,153,y+52),radius=10,fill='#22574f');d.text((114,y+7),str(n+1),font=font(28,True),fill=teal);d.text((182,y+6),point,font=font(32),fill=white)
  d.rounded_rectangle((1410,300,1794,568),radius=20,fill='#163b49',outline='#2b665f',width=2);d.text((1464,329),'25',font=font(105,True),fill=teal);d.text((1470,470),'业务交互使用规划',font=font(24),fill=white);d.text((1424,628),'最终容量以客户机验收为准',font=font(22),fill=muted)
 else:
  d.text((95,278),'让业务人员能够搭建',font=font(64,True),fill=white);d.text((95,375),'让专业人员能够分析',font=font(64,True),fill=white);d.text((95,472),'让管理者能够追溯',font=font(64,True),fill=teal)
  for n,p in enumerate(c['points']):
   x=100+n*540;d.rounded_rectangle((x,670,x+480,790),radius=17,fill='#173b4b',outline='#2e596a');d.text((x+42,707),p,font=font(34,True),fill=white)
 d.text((100,918),'真实系统录屏 · 虚构业务数据 · 中文合成配音',font=font(23),fill=muted)
 output=ENC/(c['id']+'-card.png');im.save(output);return output
def overlay(c,index):
 im=Image.new('RGBA',(1920,1080),(0,0,0,0));d=ImageDraw.Draw(im);d.rectangle((0,0,1920,94),fill=navy);d.rectangle((0,982,1920,1080),fill=navy);logo(d,34,20,51);d.text((108,18),c['title'],font=font(30,True),fill=white);d.text((110,56),c['label'],font=font(18),fill=muted);d.text((1485,33),'实机录屏 · 虚构演示数据',font=font(20),fill=muted);d.rounded_rectangle((1808,22,1882,67),radius=9,fill='#20483f');d.text((1823,29),f'{index:02}',font=font(23,True),fill=teal);d.rectangle((96,981,1824,984),fill='#20483f')
 output=ENC/(c['id']+'-overlay.png');im.save(output);return output
ordered=[];chapters=[];subtitles=[];elapsed=0
for index,c in enumerate(story['chapters'],1):
 key=c['id'];audio=WORK/'audio'/(key+'.wav')
 with wave.open(str(audio),'rb') as w:voice=w.getnframes()/w.getframerate()
 length=math.ceil((voice+1.7)*25)/25;parts=pieces(c['text']);count=sum(len(x) for x in parts);cursor=.45;entries=[]
 for part in parts:
  end=cursor+voice*len(part)/count;entries.append((cursor,end,part));subtitles.append((elapsed+cursor,elapsed+end,part));cursor=end
 ass=ENC/(key+'.ass');ass.write_text('[Script Info]\nScriptType: v4.00+\nPlayResX: 1920\nPlayResY: 1080\n[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\nStyle: Default,Microsoft YaHei,35,&H00FFFFFF,&H00FFFFFF,&H00121C28,&H00000000,0,0,0,0,100,100,0,0,1,1,0,2,80,80,31,1\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n'+''.join(f'Dialogue: 0,{asscode(s)},{asscode(e)},Default,,0,0,0,,{t}\n' for s,e,t in entries),'utf8')
 output=ENC/(key+'.mp4');ordered.append(output);chapters.append({'id':key,'title':c['title'],'start':elapsed,'end':elapsed+length,'kind':c['kind']});elapsed+=length
 if '--resume' in sys.argv and output.exists() and key!='bi':continue
 if c['kind']=='card':
  source=card(c,index);inputs=['-loop','1','-framerate','25','-i',str(source),'-i',str(audio)];graph=f'[0:v]fps=25,ass={ass.relative_to(ROOT).as_posix()},fade=t=in:st=0:d=0.35,fade=t=out:st={length-.3}:d=0.3[out];[1:a]adelay=450,apad,alimiter=limit=0.95[a]'
 else:
  if key not in shots:raise RuntimeError('Missing actual recording '+key)
  r=shots[key];slow=max(0.15,min(4.5,(length-1.0)/r['duration']));inputs=['-ss',str(r['offset']),'-t',str(r['duration']),'-i',r['video'],'-i',str(audio),'-loop','1','-i',str(overlay(c,index))]
  graph=f'[0:v]setpts={slow}*(PTS-STARTPTS),scale=1728:886:force_original_aspect_ratio=decrease,pad=1728:886:(ow-iw)/2:(oh-ih)/2:color=0x0c1c2a,fps=25,tpad=stop_mode=clone:stop_duration={length},pad=1920:1080:96:94:color=0x0c1c2a[v];[v][2:v]overlay,ass={ass.relative_to(ROOT).as_posix()},fade=t=in:st=0:d=0.25,fade=t=out:st={length-.25}:d=0.25[out];[1:a]adelay=450,apad,alimiter=limit=0.95[a]'
 run(['ffmpeg','-hide_banner','-loglevel','error','-y',*inputs,'-filter_complex',graph,'-map','[out]','-map','[a]','-t',str(length),'-c:v','libx264','-threads','6','-preset','veryfast','-crf','20','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-ar','48000','-ac','2',str(output)]);print('ENCODED',key,round(length,1),flush=True)
concat=ENC/'concat.txt';concat.write_text(''.join("file '"+p.resolve().as_posix()+"'\n" for p in ordered),'utf8');meta=ENC/'chapters.txt';meta.write_text(';FFMETADATA1\ntitle='+story['title']+'\ncomment=真实系统录屏，虚构业务数据，中文合成配音；后台等待已剪辑；25人容量按最终客户机验收\n'+''.join(f'[CHAPTER]\nTIMEBASE=1/1000\nSTART={round(c["start"]*1000)}\nEND={round(c["end"]*1000)}\ntitle={c["title"]}\n' for c in chapters),'utf8')
video=OUT/'Work统一工作台-完整业务演示.mp4';run(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','concat','-safe','0','-i',str(concat),'-i',str(meta),'-map_metadata','1','-map_chapters','1','-c','copy','-movflags','+faststart',str(video)])
(OUT/'中文字幕.srt').write_text(''.join(f'{i}\n{timecode(s)} --> {timecode(e)}\n{t}\n\n' for i,(s,e,t) in enumerate(subtitles,1)),'utf8');(OUT/'章节索引.json').write_text(json.dumps(chapters,ensure_ascii=False,indent=2),'utf8')
(OUT/'演示讲稿.md').write_text('# '+story['title']+'\n\n录制日期：2026年11月26日。实际系统录屏，虚构演示数据，中文合成配音。后台AI等待已剪辑；25人是业务交互使用规划，正式性能需按客户机验收。\n\n'+'\n\n'.join('## '+str(i)+' '+c['title']+'\n\n'+c['text'] for i,c in enumerate(story['chapters'],1)),'utf8')
poster=Image.open(ENC/'intro-card.png');poster.save(OUT/'视频封面.png')
buttons=''.join('<button data-time="'+str(c['start'])+'"><span>'+timecode(c['start'])[:8]+'</span>'+html.escape(c['title'])+'</button>' for c in chapters)
page='''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Work 一体机客户演示</title><style>*{box-sizing:border-box}body{margin:0;background:#0c1c2a;color:#edf6fa;font:15px "Microsoft YaHei",sans-serif}main{max-width:1440px;margin:35px auto;padding:0 24px}header{display:flex;align-items:center;gap:20px}h1{font-size:28px;margin:0}.logo{font-size:30px;font-weight:bold;background:#236bde;padding:8px 15px;border-radius:12px}.intro{color:#aac0cf;line-height:1.8;margin:20px 0}.layout{display:grid;grid-template-columns:minmax(0,1fr) 290px;gap:24px}video{width:100%;background:black;border-radius:12px}nav{max-height:700px;overflow:auto}button{width:100%;text-align:left;margin-bottom:9px;border:1px solid #315166;background:#162d3d;border-radius:8px;color:#e4f0f4;padding:13px 12px;font:14px "Microsoft YaHei";cursor:pointer}button:hover{border-color:#28d4b4}button span{display:inline-block;color:#28d4b4;margin-right:10px;font-size:12px}.note{line-height:1.9;color:#9db4c4;font-size:13px}a{color:#67ddc8}@media(max-width:900px){.layout{grid-template-columns:1fr}nav{display:grid;grid-template-columns:1fr 1fr;gap:8px}h1{font-size:21px}}</style><main><header><div class="logo">W</div><div><h1>Work 统一业务工作台</h1><p style="color:#8cb6b8;margin:5px 0">开发发布 · 员工使用 · 数据分析 · 审批报告</p></div></header><p class="intro">结合客户需求，观看实际操作与职级晋升全流程演示。点击右侧章节可直接跳转。</p><div class="layout"><section><video id="demo" controls preload="metadata" poster="视频封面.png" src="Work统一工作台-完整业务演示.mp4"></video><p class="note">真实系统录屏，人员与业务资料均为虚构演示；中文合成配音。后台等待已剪辑。默认按本地离线部署介绍，联网检索为可选项。25人主要使用页面和业务功能，少量SQL与AI报告排队；正式容量以客户资料和最终硬件验收为准。</p><a href="Work统一工作台-完整业务演示.mp4" download>下载 MP4</a>　<a href="演示讲稿.md">查看讲稿</a></section><nav>'''+buttons+'''</nav></div></main><script>document.querySelectorAll('button').forEach(b=>b.onclick=()=>{let v=document.getElementById('demo');v.currentTime=Number(b.dataset.time);v.play()})</script></html>'''
(OUT/'播放演示.html').write_text(page,'utf8');print('READY',round(elapsed,2),'seconds',str(video),flush=True)


