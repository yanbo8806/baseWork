import importlib.util,urllib.request,zipfile,io,json
from pathlib import Path
from datetime import date
spec=importlib.util.spec_from_file_location('demo',Path(__file__).with_name('pipe-demo-client.py'));m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
scenario=json.loads((m.FOLDER/'video/scenario.json').read_text('utf8'));today=str(date.today());checks=[]
for kind,query in [('training',''),('incoming',''),('daily','?from='+today+'&to='+today),('exchange',''),('payroll','?id='+scenario['payrunId']),('order-template',''),('receipt-template','')]:
 req=urllib.request.Request(m.BASE+'/work/pipe/export/'+kind+query,headers=m.admin.headers)
 with urllib.request.urlopen(req,timeout=90) as response:
  content=response.read();assert content.startswith(b'PK'),kind
 with zipfile.ZipFile(io.BytesIO(content)) as workbook:
  assert 'xl/worksheets/sheet1.xml' in workbook.namelist(),kind
  if kind=='training':
   xml=''.join(workbook.read(n).decode('utf8') for n in workbook.namelist() if n.endswith('.xml'));assert '2026-' in xml and '演示' in xml
 checks.append(kind+' valid XLSX');print('PASS '+checks[-1],flush=True)
(m.FOLDER/'video/export-verification.json').write_text(json.dumps({'version':m.state['version'],'count':len(checks),'checks':checks},ensure_ascii=False,indent=2),'utf8')
