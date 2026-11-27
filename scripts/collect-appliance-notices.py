from pathlib import Path
import urllib.request,json
from work_api import ROOT
folder=ROOT/'extensions/appliance-resources/licenses';folder.mkdir(exist_ok=True)
sources={
 'superset-LICENSE.txt':'https://raw.githubusercontent.com/apache/superset/6.1.0/LICENSE.txt',
 'superset-NOTICE':'https://raw.githubusercontent.com/apache/superset/6.1.0/NOTICE',
 'cloudbeaver-LICENSE':'https://raw.githubusercontent.com/dbeaver/cloudbeaver/26.2.5/LICENSE',
 'amis-LICENSE':'https://raw.githubusercontent.com/baidu/amis/6.13.0/LICENSE',
 'qwen3-4b-LICENSE':'https://huggingface.co/Qwen/Qwen3-4B-Instruct-2507/raw/main/LICENSE'
}
results=[]
for name,url in sources.items():
 try:
  data=urllib.request.urlopen(url,timeout=30).read();assert len(data)>100 and b'<html' not in data[:100].lower();(folder/name).write_bytes(data);results.append({'file':name,'source':url,'bytes':len(data)});print('Saved',name)
 except Exception as e:results.append({'file':name,'source':url,'error':str(e)});print('Not retrieved',name,str(e))
(folder/'sources.json').write_text(json.dumps(results,indent=2),'utf8')
