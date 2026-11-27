"""Package only public demo media/docs; private QA manifests are never copied."""
import argparse,json,hashlib,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];folder=ROOT/'deliverables/pipe-erp-demo-20261120';archive=folder.with_name('管材ERP-客户演示视频包-20261120.zip')
args=argparse.ArgumentParser();args.add_argument('--customer-corrections',action='store_true');opts=args.parse_args()
if opts.customer_corrections:
 folder=ROOT/'deliverables/pipe-erp-customer-corrections-20261121';archive=folder.with_name('管材ERP-客户需求修正补充-20261121.zip')
 allowed=['管材ERP-客户需求修正补充.mp4','播放演示.html','中文字幕.srt','演示讲稿与章节.md','使用说明.md','chapters.json','视频验证.json']
 if archive.exists():raise ValueError('Do not overwrite an existing delivered correction archive')
 sums={name:hashlib.sha256((folder/name).read_bytes()).hexdigest() for name in allowed};(folder/'SHA256SUMS.json').write_text(json.dumps(sums,ensure_ascii=False,indent=2),'utf8')
 with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as target:
  for name in allowed+['SHA256SUMS.json']:target.write(folder/name,arcname=folder.name+'/'+name)
 with zipfile.ZipFile(archive) as result:
  assert result.testzip() is None
  for name,digest in sums.items():assert hashlib.sha256(result.read(folder.name+'/'+name)).hexdigest()==digest,name
 print('Verified video package: '+str(archive));print('Bytes: '+str(archive.stat().st_size));print('SHA256: '+hashlib.sha256(archive.read_bytes()).hexdigest());raise SystemExit(0)
allowed=['管材ERP-客户需求全流程演示.mp4','播放演示.html','中文字幕.srt','演示讲稿与章节.md','需求覆盖与演示边界.md','使用说明.md','chapters.json','播放器预览.png','视频验证.json','播放器验证.json']
if archive.exists():raise ValueError('Do not overwrite an existing delivered video archive')
for name in allowed:
 if not (folder/name).is_file():raise ValueError('Missing '+name)
sums={name:hashlib.sha256((folder/name).read_bytes()).hexdigest() for name in allowed};(folder/'SHA256SUMS.json').write_text(json.dumps(sums,ensure_ascii=False,indent=2),'utf8')
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as target:
 for name in allowed+['SHA256SUMS.json']:target.write(folder/name,arcname=folder.name+'/'+name)
with zipfile.ZipFile(archive) as result:
 assert result.testzip() is None
 for name,digest in sums.items():assert hashlib.sha256(result.read(folder.name+'/'+name)).hexdigest()==digest,name
print('Verified video package: '+str(archive));print('Bytes: '+str(archive.stat().st_size));print('SHA256: '+hashlib.sha256(archive.read_bytes()).hexdigest())
