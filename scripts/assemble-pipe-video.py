"""Encode actual UI recordings with Chinese narration, subtitles and chapter markers."""
import argparse,json,subprocess,time,textwrap,html,hashlib
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
parser=argparse.ArgumentParser();parser.add_argument('--round-two',action='store_true');parser.add_argument('--customer-corrections',action='store_true');parser.add_argument('--full-requirements',action='store_true');parser.add_argument('--watch',action='store_true');parser.add_argument('--one');args=parser.parse_args()
args.full_requirements=args.full_requirements or args.round_two
ROOT=Path(__file__).resolve().parents[1];WORK=ROOT/'.runtime/pipe-erp/video'/('round-two' if args.round_two else 'full-requirements' if args.full_requirements else 'customer-corrections' if args.customer_corrections else '');OUT=ROOT/'deliverables'/('pipe-erp-round2-20261121' if args.round_two else 'pipe-erp-full-requirements-20261121' if args.full_requirements else 'pipe-erp-customer-corrections-20261121' if args.customer_corrections else 'pipe-erp-demo-20261120')
OUT.mkdir(parents=True,exist_ok=True);(WORK/'encoded').mkdir(exist_ok=True);(WORK/'overlays').mkdir(exist_ok=True)
story=json.loads((ROOT/'scripts'/('pipe-round2-story.json' if args.round_two else 'pipe-full-demo-story.json' if args.full_requirements else 'pipe-customer-demo-story.json' if args.customer_corrections else 'pipe-video-story.json')).read_text('utf8'));expected=[(c,s,i+1) for c in story['chapters'] for i,s in enumerate(c['shots'])]
FONT='C:/Windows/Fonts/msyh.ttc';BOLD='C:/Windows/Fonts/msyhbd.ttc'
def run(args):
 result=subprocess.run(args,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
 if result.returncode:raise RuntimeError(result.stderr.decode('utf8',errors='replace')[-2500:])
 return result.stdout
def stamp(seconds,ass=False):
 h=int(seconds//3600);m=int(seconds%3600//60);s=seconds%60
 return f'{h}:{m:02d}:{s:05.2f}' if ass else f'{h:02d}:{m:02d}:{int(s):02d},{int(s%1*1000):03d}'
def chunks(text,limit=29):
 import re
 pieces=re.findall(r'[^。；！？]+[。；！？]?',text);result=[]
 for sentence in pieces:
  while len(sentence)>limit:
   cut=max(sentence.rfind('，',0,limit+1),sentence.rfind('、',0,limit+1));cut=cut+1 if cut>9 else limit;result.append(sentence[:cut]);sentence=sentence[cut:]
  if sentence:result.append(sentence)
 return result
def caption_entries(shot,offset=0):
 pieces=chunks(shot['text']);total=sum(len(x) for x in pieces);current=.35;available=shot['audioDuration'];result=[]
 for text in pieces:
  end=current+available*len(text)/total;result.append((offset+current,offset+end,text));current=end
 return result
def overlay(chapter,mobile,key,accelerated=False):
 image=Image.new('RGBA',(1920,1080),(0,0,0,0));d=ImageDraw.Draw(image);d.rectangle((0,0,1920,62),fill='#0e2c3f');d.rectangle((0,976,1920,1080),fill=(9,26,38,238))
 d.text((50,15),chapter['id'][:2]+'  '+chapter['title'],font=ImageFont.truetype(BOLD,27),fill='white');d.text((1490,20),'真实系统录屏 · 演示数据',font=ImageFont.truetype(FONT,20),fill='#b0d7d1')
 if accelerated:
  d.rounded_rectangle((1390,77,1745,116),radius=7,fill='#194f60');d.text((1402,83),'识别等待已加速，操作画面保留',font=ImageFont.truetype(FONT,19),fill='white')
 if mobile:
  public=key=='14-trace-2'
  d.text((200,180),'客户扫码端' if public else '车间手机端',font=ImageFont.truetype(BOLD,48),fill='#78d8c5')
  for i,line in enumerate(textwrap.wrap(chapter['title'],15)):d.text((200,280+i*65),line,font=ImageFont.truetype(BOLD,42),fill='white')
  for i,line in enumerate(['免登录查询','仅公开登记信息','批次 / 标签状态 / 查询次数'] if public else ['大按钮 · 少填写','岗位权限控制','一次录入，关联业务进度']):d.text((200,500+i*65),line,font=ImageFont.truetype(FONT,29),fill='#c1d7e0')
  d.rounded_rectangle((1141,64,1595,974),radius=24,outline='#5e999c',width=3)
 target=WORK/'overlays'/f'{key}.png';image.save(target);return target
def encode(record,chapter):
 key=record['key'];target=WORK/'encoded'/f'{key}.mp4';signature=WORK/'encoded'/f'{key}.json';fingerprint=hashlib.sha256((json.dumps(record,sort_keys=True)+('public-overlay-v2' if key=='14-trace-2' else '')).encode()).hexdigest()
 if target.exists() and signature.exists() and json.loads(signature.read_text())['input']==fingerprint:return target
 ass=WORK/'overlays'/f'{key}.ass';entries=caption_entries(record)
 header='''[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 2
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,Microsoft YaHei,34,&H00FFFFFF,&H00FFFFFF,&H00101E28,&H00000000,0,0,0,0,100,100,0,0,1,1,0,2,100,100,30,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
'''
 ass.write_text(header+''.join(f'Dialogue: 0,{stamp(s,True)},{stamp(e,True)},Default,,0,0,0,,{t}\n' for s,e,t in entries),'utf8')
 ov=overlay(chapter,record['mobile'],key,record.get('acceleratedWait',False));seconds=record['duration'];video=Path(record['video']);relative=ass.relative_to(ROOT).as_posix()
 scale='scale=430:900,pad=1920:1080:1153:70:color=0x102e42' if record['mobile'] else 'scale=1600:900,pad=1920:1080:160:70:color=0x102e42'
 if record.get('acceleratedWait'):
  end=record['rawDuration']-10;ratio=max(.01,(seconds-14)/(end-4));tail=4+(end-4)*ratio;prefix=f"[0:v]setpts=PTS-STARTPTS,setpts='if(lt(T,4),T,if(lt(T,{end}),4+(T-4)*{ratio},{tail}+T-{end}))/TB',"
 else:prefix='[0:v]setpts=PTS-STARTPTS,'
 graph=prefix+f'{scale},setsar=1,fps=25,tpad=stop_mode=clone:stop_duration={seconds}[v];[v][2:v]overlay=0:0,ass={relative}[out];[1:a]adelay=350,apad,afade=t=out:st={max(.5,seconds-.5)}:d=0.4[a]'
 run(['ffmpeg','-hide_banner','-loglevel','error','-y','-ss',str(max(0,record['offset'])),'-i',str(video),'-i',record['audio'],'-loop','1','-i',str(ov),'-filter_complex',graph,'-map','[out]','-map','[a]','-t',str(seconds),'-c:v','libx264','-preset','veryfast','-crf','21','-pix_fmt','yuv420p','-c:a','aac','-b:a','128k','-ar','48000','-ac','2','-movflags','+faststart',str(target)])
 signature.write_text(json.dumps({'input':fingerprint}),'utf8');print('ENCODED '+key,flush=True);return target
def finalize(records):
 ordered=[records[c['id']+'-'+str(i)] for c,s,i in expected];concat=WORK/'encoded/concat.txt';concat.write_text(''.join("file '"+(WORK/'encoded'/(r['key']+'.mp4')).resolve().as_posix()+"'\n" for r in ordered),'utf8')
 timeline=[];elapsed=0;subtitles=[]
 for c in story['chapters']:
  begin=elapsed
  for i,s in enumerate(c['shots'],1):
   r=records[c['id']+'-'+str(i)];subtitles+=caption_entries(r,elapsed);elapsed+=float(r['duration'])
  timeline.append({'id':c['id'],'title':c['title'],'start':begin,'end':elapsed})
 metadata=WORK/'encoded/chapters.txt';metadata.write_text(';FFMETADATA1\ntitle='+story['title']+'\nartist=baseWork\ncomment=真实系统录屏；合成演示数据；中文合成解说\n'+''.join(f'[CHAPTER]\nTIMEBASE=1/1000\nSTART={round(c["start"]*1000)}\nEND={round(c["end"]*1000)}\ntitle={c["title"]}\n' for c in timeline),'utf8')
 video=OUT/('管材ERP-需求逐项实操演示.mp4' if args.full_requirements else '管材ERP-客户需求修正补充.mp4' if args.customer_corrections else '管材ERP-客户需求全流程演示.mp4');run(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','concat','-safe','0','-i',str(concat),'-i',str(metadata),'-map_metadata','1','-map_chapters','1','-c','copy','-movflags','+faststart',str(video)])
 (OUT/'中文字幕.srt').write_text(''.join(f'{i}\n{stamp(s)} --> {stamp(e)}\n{t}\n\n' for i,(s,e,t) in enumerate(subtitles,1)),'utf8');(OUT/'chapters.json').write_text(json.dumps(timeline,ensure_ascii=False,indent=2),'utf8')
 lines=['# '+story['title'],'',f'时长约 {elapsed/60:.1f} 分钟；1920×1080；中文合成解说与内嵌字幕。','录屏来自本机真实系统，使用合成业务数据。没有连接客户企业微信、管家婆、金蝶或真实PLC。','','## 章节与解说','']
 for c in story['chapters']:
  point=next(x for x in timeline if x['id']==c['id']);lines+=['### '+stamp(point['start'])[:8]+' '+c['title'],'']+[s['text'] for s in c['shots']]+['']
 (OUT/'演示讲稿与章节.md').write_text('\n'.join(lines),'utf8')
 links=''.join(f'<button onclick="jump({c["start"]:.3f})"><span>{int(c["start"]//60):02d}:{int(c["start"]%60):02d}</span>{html.escape(c["title"])}</button>' for c in timeline)
 player='''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><title>管材ERP · 客户需求演示</title><style>body{font-family:Microsoft YaHei,sans-serif;background:#0f2637;color:#e4eff4;margin:0;padding:30px}h1{margin:0 0 10px;font-size:26px}p{color:#afc7d0}main{display:grid;grid-template-columns:minmax(0,1fr) 340px;gap:24px}video{width:100%;background:#000}nav{max-height:78vh;overflow:auto}button{display:block;width:100%;background:#183c4e;border:1px solid #2f5967;color:white;text-align:left;padding:14px;margin-bottom:8px;border-radius:8px;font-size:15px;cursor:pointer}span{color:#76d6c6;margin-right:12px}@media(max-width:900px){main{display:block}}</style><h1>管材制造 ERP｜客户需求全流程演示</h1><p>真实系统录屏 · 合成业务数据 · 中文解说与字幕 · 点击章节跳转</p><main><section><video controls preload="metadata" src="管材ERP-客户需求全流程演示.mp4"></video><p>企业微信、管家婆、金蝶模板和真实设备尚需客户现场联调。</p></section><nav>'''+links+'''</nav></main><script>function jump(t){let v=document.querySelector('video');v.currentTime=t;v.play()}</script></html>'''
 video_name='管材ERP-需求逐项实操演示.mp4' if args.full_requirements else '管材ERP-客户需求修正补充.mp4' if args.customer_corrections else '管材ERP-客户需求全流程演示.mp4'
 title=story['title']
 note='本段使用本机真实系统和合成数据录制；企业微信、管家婆、金蝶及设备仍待客户现场配置与联调。' if args.customer_corrections else '企业微信、管家婆、金蝶模板和真实设备尚需客户现场联调。'
 player=player.replace('管材ERP-客户需求全流程演示.mp4',video_name).replace('企业微信、管家婆、金蝶模板和真实设备尚需客户现场联调。',note).replace('管材ERP · 客户需求演示',html.escape(title)).replace('管材制造 ERP｜客户需求全流程演示',html.escape(title))
 player=player.replace('管材ERP · 客户需求演示',html.escape(story['title'])).replace('管材制造 ERP｜客户需求全流程演示',html.escape(story['title']))
 (OUT/'播放演示.html').write_text(player,'utf8');print('VIDEO READY '+str(video),flush=True)
def main():
 p=argparse.ArgumentParser();p.add_argument('--watch',action='store_true');p.add_argument('--one');p.add_argument('--customer-corrections',action='store_true');p.add_argument('--full-requirements',action='store_true');p.add_argument('--round-two',action='store_true');args=p.parse_args()
 while True:
  path=WORK/'recording.json';data=json.loads(path.read_text('utf8')) if path.exists() else {'shots':[]};records={r['key']:dict(r) for r in data['shots'] if r.get('ok')}
  if args.round_two:
   for r in records.values():
    if r['action']=='full-ocr-upload' and r['duration']>r['audioDuration']+15:
     r['rawDuration']=r['duration'];r['duration']=max(r['audioDuration']+2,28);r['acceleratedWait']=True
   (WORK/'edit-decisions.json').write_text(json.dumps({'version':data.get('version'),'shots':list(records.values())},ensure_ascii=False,indent=2),'utf8')
  for c,s,i in expected:
   key=c['id']+'-'+str(i)
   if key in records and (not args.one or args.one==key):encode(records[key],c)
  if args.one:return
  if len(records)==len(expected):finalize(records);return
  if not args.watch:raise ValueError(f'Missing {len(expected)-len(records)} recordings')
  time.sleep(5)
if __name__=='__main__':main()

