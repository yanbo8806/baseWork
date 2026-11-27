"""Retain only text-free decorative photographs. Maps, labels, heat and data remain code layers."""
from pathlib import Path
import json
import hashlib
import shutil
import numpy as np
import cv2
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
reference=ROOT/'.runtime/safety-screens/references'
target=ROOT/'app/yudao-ui-admin-vue3/public/safety-screen'
target.mkdir(parents=True,exist_ok=True)
assets=[
 ('fire.png','fire-city-left.png',(0,0,355,98),'city skyline decoration without dashboard text'),
 ('fire.png','fire-city-right.png',(1315,48,1668,104),'city skyline decoration without dashboard text'),
 ('fire.png','commercial-photo.png',(1271,265,1378,345),'building photograph only'),
 ('geology.png','slope-photo.png',(826,802,985,895),'slope photograph only; decorative play overlay removed'),
 ('geology.png','quarry-photo.png',(998,799,1160,895),'static aerial video-thumbnail photograph; never used as the main terrain scene'),
]
manifest=[]
for filename,name,box,role in assets:
    source=reference/filename
    with Image.open(source) as image:
        crop=image.crop(box)
        if name=='slope-photo.png':
            pixels=np.array(crop.convert('RGB'))
            mask=np.zeros(pixels.shape[:2],np.uint8)
            cv2.circle(mask,(81,49),20,255,-1)
            crop=Image.fromarray(cv2.inpaint(pixels,mask,3,cv2.INPAINT_TELEA))
        crop.save(target/name)
    manifest.append({'file':name,'source':filename,'box':box,'role':role,'sha256':hashlib.sha256((target/name).read_bytes()).hexdigest()})
terrain=ROOT/'extensions/tourism-dashboard/public/terrain/xianyang'
shutil.copyfile(terrain/'dem/9/411/201.png',target/'mountain-dem.png')
shutil.copyfile(terrain/'ATTRIBUTION.md',target/'TERRAIN-ATTRIBUTION.md')
manifest.append({'file':'mountain-dem.png','source':'existing Mapzen Terrain Tiles 9/411/201; USGS SRTM/GMTED2010','role':'attributed morphology remapped into an artistic synthetic quarry; not site coordinates','attribution':'TERRAIN-ATTRIBUTION.md'})
(target/'assets.json').write_text(json.dumps({'license':'User-provided references for this reconstruction; commercial reuse requires confirmation of rights.','assets':manifest},ensure_ascii=False,indent=2),'utf8')
print('Prepared',len(assets),'text-free decorative assets; no dashboard panel or map used as an image')
