"""Render one representative frame per recorded action for visual QA and evidence review."""
from pathlib import Path
import json,subprocess
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[1];WORK=ROOT/'.runtime/pipe-erp/video/round-two';OUT=ROOT/'deliverables/pipe-erp-round2-20261121';record=json.loads((WORK/'edit-decisions.json').read_text('utf8'));font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',16)
story=json.loads((ROOT/'scripts/pipe-round2-story.json').read_text('utf8'));keys=[c['id']+'-'+str(i+1) for c in story['chapters'] for i in range(len(c['shots']))];rows={s['key']:s for s in record['shots']};frames=[]
for key in keys:
 video=WORK/'encoded'/(key+'.mp4');data=json.loads(subprocess.run(['ffprobe','-v','error','-show_format','-of','json',str(video)],capture_output=True,check=True).stdout);duration=float(data['format']['duration']);sample=WORK/'frames'/(key+'-encoded.png')
 subprocess.run(['ffmpeg','-v','error','-y','-ss',str(max(0,duration-2)),'-i',str(video),'-frames:v','1',str(sample)],capture_output=True,check=True);frames.append((key,rows[key]['action'],sample))
for page in range((len(frames)+14)//15):
 subset=frames[page*15:(page+1)*15];sheet=Image.new('RGB',(1440,5*310),'#edf3ef');d=ImageDraw.Draw(sheet)
 for i,(key,action,file) in enumerate(subset):
  x=(i%3)*480;y=(i//3)*310;im=Image.open(file);im.thumbnail((480,270));sheet.paste(im,(x,y));d.text((x+8,y+275),key+' '+action,fill='#2b5146',font=font)
 sheet.save(OUT/f'画面核对-{page+1}.png')
(OUT/'画面验证.json').write_text(json.dumps({'version':record['version'],'sampledShots':len(frames),'sheets':(len(frames)+14)//15,'allFramesDecoded':True,'note':'One encoded end-state per action for visual inspection; OCR processing wait compressed with visible annotation'},ensure_ascii=False,indent=2),'utf8');print('Decoded '+str(len(frames))+' scene frames.')
